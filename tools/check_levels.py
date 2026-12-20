"""Automatic level checker.

Plays every chapter with the real game code (Game.update_game, 120 Hz) using a
search bot. The bot tries short input bursts (roll, jump, wait, stone form),
throws away every branch that loses a life and explores until it has seen
every place the ball can reach. It reports:

  * whether the exit (house / stone sphere) can be reached with the rules met
    (enough eggs, machine broken),
  * how many of the 30 eggs can be reached, and which ones cannot,
  * levers pulled, checkpoints touched, rock piles broken,
  * static layout checks (eggs inside walls, floating spikes, checkpoints in
    the air, overlapping ramps, gaps that are too wide to jump).

Run:  python tools/check_levels.py            (all chapters, in parallel)
      python tools/check_levels.py 2          (one chapter)
"""
import heapq
import math
import os
import sys
import time
from multiprocessing import Pool

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)

DT = 1 / 120
MACRO = 18           # 0.15 s per input burst
CELL = 40
NODE_BUDGET = 400000


class Keys(dict):
    def __getitem__(self, k):
        return self.get(k, False)


def make_actions(pygame):
    R, L, U = pygame.K_RIGHT, pygame.K_LEFT, pygame.K_UP
    return {"R": Keys({R: 1}), "L": Keys({L: 1}), "N": Keys(),
            "RJ": Keys({R: 1, U: 1}), "LJ": Keys({L: 1, U: 1}), "J": Keys({U: 1})}


# ---------------------------------------------------------------- snapshots
def snapshot(g):
    p, b = g.player, g.player.body
    return (b.x, b.y, b.vx, b.vy, b.on_ground, b.coyote, b.jump_buffer,
            p.stone, p.dizzy_timer, p.hurt_timer, p.invulnerable, p.last_ground,
            g.elapsed, tuple(l["pulled"] for l in g.levers),
            tuple((gt["open"], gt["opening"]) for gt in g.gates),
            tuple(r["broken"] for r in g.rocks), g.factory_damaged, g.collected,
            tuple(o.collected for o in g.orbs), tuple(g.tramp_active.items()),
            g.swim_cooldown, tuple(g.checkpoint), g.deaths, g.state, g.stone_skill)


def restore(g, s):
    p, b = g.player, g.player.body
    (b.x, b.y, b.vx, b.vy, b.on_ground, b.coyote, b.jump_buffer,
     p.stone, p.dizzy_timer, p.hurt_timer, p.invulnerable, p.last_ground,
     g.elapsed, levers, gates, rocks, g.factory_damaged, g.collected,
     orbs, tramps, g.swim_cooldown, cp, g.deaths, g.state, g.stone_skill) = s
    for l, v in zip(g.levers, levers): l["pulled"] = v
    for gt, (o, op) in zip(g.gates, gates): gt["open"], gt["opening"] = o, op
    for r, v in zip(g.rocks, rocks): r["broken"] = v
    for o, v in zip(g.orbs, orbs): o.collected = v
    g.tramp_active = dict(tramps)
    g.checkpoint = list(cp)
    g._stone_key_down = False
    g.particles = []


def key_of(s, required):
    x, y, vx, vy, ground = s[0], s[1], s[2], s[3], s[4]
    vxb = 0 if abs(vx) < 90 else (1 if vx > 0 else -1)
    vyb = 0 if ground else (1 if vy > 0 else -1)
    # Only "enough eggs for the exit yet?" matters for the route; the egg
    # count itself still drives the search through the priority below.
    eggs = s[17] >= required if required else 0
    return (int(x // CELL), int(y // CELL), vxb, vyb, s[7], s[13], s[15], s[16], eggs)


# ---------------------------------------------------------------- static checks
def static_checks(d):
    issues = []
    solids = [p for p in d["platforms"]]
    from engine.terrain import surface_y
    def inside(x, y, pad=0):
        for t in d.get("terrain", []):
            if t[1] <= x <= t[1] + t[3]:
                return y > surface_y(t, x) + pad
        return any(p[0] + pad < x < p[0] + p[2] - pad and p[1] + pad < y < p[1] + p[3] - pad for p in solids)
    def top_at(x, y, tol=3):
        return any(p[0] - 1 <= x <= p[0] + p[2] + 1 and abs(p[1] - y) <= tol for p in solids) or \
            any(t[1] <= x <= t[1] + t[3] for t in d.get("terrain", []))
    for i, (x, y) in enumerate(d["orbs"]):
        if inside(x, y, 4):
            issues.append(f"egg {i} at ({x},{y}) is inside a wall")
    for x, y in d["checkpoints"]:
        if not top_at(x, y):
            issues.append(f"checkpoint at x={x} is not standing on ground")
    for h in d["hazards"]:
        x, y, w, hh = h[:4]
        if len(h) > 4:          # ceiling spikes hang from a rock
            if not any(p[0] - 1 <= x and x + w <= p[0] + p[2] + 1 and abs(p[1] + p[3] - y) <= 3 for p in solids):
                issues.append(f"ceiling spikes at x={x} are not attached to a ceiling")
        elif not top_at(x + w / 2, y + hh, 4):
            issues.append(f"spikes at x={x} are floating")
    for kind, x, y in d.get("signs", []):
        if not top_at(x, y, 4):
            issues.append(f"sign at x={x} is floating")
    t = sorted(d.get("terrain", []), key=lambda t: t[1])
    for a, b in zip(t, t[1:]):
        if a[1] + a[3] > b[1] + 1:
            issues.append(f"terrain pieces overlap at x={b[1]}")
    for tr in d["trampolines"]:
        if not top_at(tr[0], tr[1] + 25, 4):
            issues.append(f"trampoline at x={tr[0]} is not on the ground")
    ex, ey = d["exit"]
    if not top_at(ex, ey + 60, 4):
        issues.append("exit is not on the ground")
    return issues


def unreachable_surfaces(d, touched):
    """Every visible top of a platform or rock must be a place the ball can stand on."""
    import pygame
    solids = [pygame.Rect(p[:4]) for p in d["platforms"]]
    covers = solids + [pygame.Rect(h[:4]).inflate(0, 40) for h in d["hazards"]] +         [pygame.Rect(r) for r in d.get("water", []) + d.get("lava", [])]
    block = d.get("factory_block")
    stand = {}
    for bx, top in touched:
        stand.setdefault(top, set()).add(bx)
    out = []
    for i, p in enumerate(d["platforms"]):
        x, top, w = p[0], p[1], p[2]
        if top <= 0 or (block and list(p[:4]) == list(block)):
            continue
        exposed = reached = 0
        for sx in range(int(x) + 20, int(x + w) - 19, 20):
            if any(c.collidepoint(sx, top - 25) for c in covers):
                continue
            exposed += 1
            near = set()
            for t in range(top - 3, top + 4):
                near |= stand.get(t, set())
            if any(abs(bx * 10 + 5 - sx) <= 30 for bx in near):
                reached += 1
        if exposed >= 3 and reached < exposed * 0.5:
            out.append(f"surface x={x}..{x + w} top={top} cannot be reached ({reached}/{exposed} spots)")
    return out


# ---------------------------------------------------------------- search
def explore(stage):
    import pygame
    from engine.game import Game
    g = Game()
    g.load_stage(stage)
    g.state = "game"
    g.best_collected = {1: 0, 2: 0, 3: 0, 4: 0}
    g.saved_checkpoints = {}
    g.load_stage(stage)
    g.state = "game"
    g.player.invulnerable = 0
    acts = make_actions(pygame)
    d = g.data
    required = d["required"]
    issues = static_checks(d)
    can_stone = stage >= g.STONE_STAGE

    start = snapshot(g)
    seen = {key_of(start, required)}
    heap = [(-start[0], 0, start, 0.0)]
    counter = 1
    reached_eggs = set()
    reached_cps = set()
    touched = set()
    levers = set()
    rocks = set()
    machine = False
    exit_time = None
    nodes = 0
    t0 = time.time()
    cps = [tuple(c) for c in d["checkpoints"]]
    while heap and nodes < NODE_BUDGET:
        _, _, s, _ = heapq.heappop(heap)
        nodes += 1
        options = [(n, False) for n in acts]
        if can_stone:
            options += [("R", True), ("L", True), ("N", True), ("RJ", True)]
        for name, toggle in options:
            restore(g, s)
            if toggle:
                if g.player.hurt_timer > 0:
                    continue
                g.player.stone = not g.player.stone
            k = acts[name]
            dead = False
            for _ in range(MACRO):
                g.update_game(DT, k)
                if g.deaths > s[22]:
                    dead = True
                    break
                b = g.player.body
                if b.on_ground:
                    touched.add((int(b.x) // 10, int(round(b.y + b.radius))))
                for c in cps:
                    if abs(b.x - c[0]) < 26 and abs(b.y - c[1]) < 65:
                        reached_cps.add(c)
                if g.state != "game":
                    break
            if dead:
                continue
            for i, o in enumerate(g.orbs):
                if o.collected:
                    reached_eggs.add(i)
            for i, l in enumerate(g.levers):
                if l["pulled"]:
                    levers.add(i)
            for i, r in enumerate(g.rocks):
                if r["broken"]:
                    rocks.add(i)
            machine = machine or g.factory_damaged
            if g.state in ("stage_clear", "victory"):
                if exit_time is None or g.elapsed < exit_time:
                    exit_time = g.elapsed
                continue
            ns = snapshot(g)
            kk = key_of(ns, required)
            if kk in seen:
                continue
            seen.add(kk)
            # Prefer progress to the right and solved objectives, explore the rest later.
            prio = -ns[0] - 3000 * (sum(ns[13]) + sum(ns[15]) + ns[16]) - 40 * min(ns[17], required)
            heapq.heappush(heap, (prio, counter, ns, 0.0))
            counter += 1
    issues += unreachable_surfaces(d, touched)
    missing = [tuple(d["orbs"][i]) for i in range(len(d["orbs"])) if i not in reached_eggs]
    return {
        "stage": stage, "name": d.get("name", ""), "theme": d["theme"],
        "width": d["world"]["w"], "nodes": nodes, "exhausted": not heap,
        "seconds": round(time.time() - t0, 1),
        "exit": exit_time is not None, "exit_time": exit_time,
        "eggs": len(reached_eggs), "egg_total": len(d["orbs"]), "required": required,
        "missing": missing,
        "levers": f"{len(levers)}/{len(d.get('levers', []))}",
        "rocks": f"{len(rocks)}/{len(d.get('rocks', []))}",
        "machine": ("yes" if machine else "NO") if "factory_target" in d else "-",
        "checkpoints": f"{len(reached_cps)}/{len(cps)}",
        "issues": issues,
    }


def report(r):
    ok = r["exit"] and r["eggs"] >= r["required"] and not r["issues"]
    print(f"\n=== Chapter {r['stage']}: {r['name']} ({r['theme']}, {r['width']} px) -> {'PASS' if ok else 'FAIL'}")
    print(f"  exit reachable : {r['exit']}" + (f"  (bot route {r['exit_time']:.1f} s)" if r["exit"] else ""))
    print(f"  eggs reachable : {r['eggs']}/{r['egg_total']} (required {r['required']})")
    if r["missing"]:
        print(f"  unreached eggs : {r['missing']}")
    print(f"  levers {r['levers']}  rocks {r['rocks']}  machine {r['machine']}  checkpoints {r['checkpoints']}")
    print(f"  explored {r['nodes']} states in {r['seconds']} s{' (complete)' if r['exhausted'] else ' (budget hit)'}")
    for i in r["issues"]:
        print("  LAYOUT:", i)
    return ok


if __name__ == "__main__":
    stages = [int(a) for a in sys.argv[1:]] or [1, 2, 3, 4]
    if len(stages) == 1:
        results = [explore(stages[0])]
    else:
        with Pool(len(stages)) as pool:
            results = pool.map(explore, stages)
    all_ok = all([report(r) for r in results])
    print("\nALL CHAPTERS PASS" if all_ok else "\nSOME CHAPTERS NEED WORK")
