"""Builds levels/stage_01.json .. stage_04.json.

Run:  python tools/build_levels.py
Then: python tools/check_levels.py   (plays every chapter automatically)

Units are world pixels. G is the main ground line, world height H.
Layers: G is the ground; every chapter also has upper layers (canopies,
galleries, summits) that are part of the route and hold eggs.  Rock ceilings
that are not meant to be walked on start at y=0, so no unreachable grass-top
surface is ever visible.

Physics reference (see entities/player.py):
  rubber jump  : rises 132 px, clears gaps up to ~200 px
  stone jump   : rises 85 px
  trampoline   : rises ~340 px
  wind column  : the ball hovers ~55 px under the column top
  water        : the rubber ball floats with its centre on the surface
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
G, H = 1600, 2400


class Level:
    def __init__(self, name, theme, width, required, **extra):
        self.d = {"name": name, "theme": theme, "world": {"w": width, "h": H},
                  "spawn": [120, G - 50], "exit": [width - 400, G - 60], "required": required,
                  "platforms": [], "orbs": [], "trampolines": [], "hazards": [], "checkpoints": [],
                  "decor": [], "terrain": [], "signs": [], "saws": [], "levers": [], "gates": [],
                  "water": [], "wind": [], "lava": [], "rocks": []}
        self.d.update(extra)

    # --- solid geometry
    def floor(self, x0, x1, top=G):
        self.d["platforms"].append([x0, top, x1 - x0, H - top])

    def plat(self, x, y, w, h=26):
        self.d["platforms"].append([x, y, w, h])

    def rock(self, x, y, w, h):
        self.d["platforms"].append([x, y, w, h, "rock"])

    def ramp(self, x, y0, w, y1):
        self.d["terrain"].append(["ramp", x, y0, w, y1])

    def bump(self, x, w=130, h=61, y=G):
        self.d["terrain"].append(["speed_bump", x, y, w, h])

    def bowl(self, x, w=150, h=45, y=G):
        self.d["terrain"].append(["slope_down", x, y, w, h])

    # --- hazards
    def spikes(self, x, ground, w):
        self.d["hazards"].append([x, ground - 18, w, 18])

    def ceiling_spikes(self, x, ceiling, w):
        self.d["hazards"].append([x, ceiling, w, 22, "down"])

    def saw(self, x, y):
        self.d["saws"].append([x, y])

    def pit_spikes(self, x0, x1, depth=200):
        """A pit with a floor covered in spikes (falling in costs a life)."""
        self.floor(x0, x1, G + depth)
        self.spikes(x0 + 4, G + depth, x1 - x0 - 8)

    # --- gameplay objects
    def egg(self, x, y):
        self.d["orbs"].append([x, y])

    def eggs(self, x0, x1, y, n):
        for i in range(n):
            self.egg(round(x0 + (x1 - x0) * i / max(1, n - 1)), y)

    def tramp(self, x, ground):
        self.d["trampolines"].append([x, ground - 25])

    def checkpoint(self, x, ground=G):
        self.d["checkpoints"].append([x, ground])

    def lever(self, x, ground, gate):
        self.d["levers"].append([x, ground, gate])

    def gate(self, x, ceiling, ground=G):
        """A red pillar standing under a rock ceiling; it slides up into the rock when opened."""
        self.d["gates"].append([x, ceiling, 46, ground - ceiling])

    def water(self, x, y, w, h):
        self.d["water"].append([x, y, w, h])

    def lava(self, x, y, w, h):
        self.d["lava"].append([x, y, w, h])

    def wind(self, x, y, w, h):
        self.d["wind"].append([x, y, w, h])

    def boulder(self, x, ground=G, w=110, h=170):
        self.d["rocks"].append([x, ground - h, w, h])

    def sign(self, kind, x, ground=G):
        self.d["signs"].append([kind, x, ground])

    def decor(self, *xs, ground=G):
        for x in xs:
            self.d["decor"].append([x, ground])

    def machine(self, x, ground):
        self.d["factory_target"] = [x, ground - 100]
        self.d["factory_block"] = [x - 93, ground - 100, 186, 100]
        self.d["platforms"].append([x - 93, ground - 100, 186, 100])

    def exit(self, x, ground=G):
        self.d["exit"] = [x, ground - 60]

    def save(self, number, eggs=30):
        assert len(self.d["orbs"]) == eggs, (self.d["name"], len(self.d["orbs"]))
        path = ROOT / "levels" / f"stage_{number:02d}.json"
        path.write_text(json.dumps(self.d, indent=1), encoding="utf8")
        print(f"stage {number}: {self.d['name']:<22} width {self.d['world']['w']}  "
              f"platforms {len(self.d['platforms'])}  eggs {len(self.d['orbs'])}")


# =====================================================================
# Chapter 1 - Green Valley: rolling, jumping and ramps on three layers:
# the meadow, hill tops and tree canopies high above.
# =====================================================================
def chapter1():
    L = Level("Green Valley", "forest", 11800, 15)
    # A: first meadow, a staircase up to the first canopy
    L.floor(0, 1700)
    L.sign("right", 230)
    L.egg(470, G - 20)
    L.bump(700)
    L.egg(765, G - 110)
    L.plat(1000, G - 110, 170)
    L.egg(1085, G - 150)
    L.plat(1250, G - 220, 130)
    L.plat(1460, G - 330, 130)
    L.plat(1650, G - 440, 450)                 # canopy over the first gap
    L.eggs(1760, 2000, G - 480, 2)
    L.decor(160, 620)
    # B: ramp to the high meadow, steps to the second canopy
    L.floor(1850, 2700)
    L.checkpoint(1950)
    L.egg(2200, G - 20)
    L.ramp(2400, G, 300, G - 160)
    L.floor(2700, 3600, G - 160)
    L.spikes(3060, G - 160, 44)
    L.eggs(2850, 3300, G - 180, 2)
    L.decor(2800, ground=G - 160)
    L.plat(3350, G - 270, 130)
    L.plat(3560, G - 380, 130)
    L.plat(3760, G - 490, 560, 30)             # second canopy
    L.eggs(3850, 4200, G - 530, 3)
    # C: down into the valley: tunnel under the hill or over its top
    L.ramp(3600, G - 160, 300, G)
    L.floor(3600, 5800)
    L.checkpoint(3980)
    L.plat(4330, G - 115, 140)
    L.plat(4470, G - 225, 130)
    L.rock(4600, G - 330, 800, 250)            # the hill; the tunnel runs under it
    L.eggs(4800, 5200, G - 20, 2)
    L.eggs(4750, 5200, G - 360, 2)
    L.plat(5480, G - 430, 130)                 # hidden ledge
    L.eggs(5510, 5580, G - 470, 2)
    L.decor(5700)
    # D: rolling meadow
    L.floor(5960, 7400)
    L.checkpoint(6010)
    L.bowl(6150)
    L.egg(6225, G + 10)
    L.bump(6450)
    L.egg(6515, G - 110)
    L.bowl(6750, 170, 50)
    L.egg(6835, G + 12)
    L.spikes(7060, G, 60)
    L.egg(7250, G - 20)
    L.decor(6100, 6400, 7300)
    # E: floating bridge over a chasm
    L.plat(7450, G - 60, 160)
    L.plat(7720, G - 120, 150)
    L.plat(8000, G - 60, 160)
    L.egg(7530, G - 100); L.egg(7795, G - 160); L.egg(8080, G - 100)
    # F: a tall staircase above a spike field up to the sky ledge
    L.floor(8300, 9800)
    L.checkpoint(8350)
    L.spikes(8700, G, 150)
    L.plat(8600, G - 120, 150)
    L.plat(8850, G - 230, 150)
    L.plat(9100, G - 340, 180)
    L.plat(9380, G - 450, 150)
    L.plat(9620, G - 560, 260)                 # sky ledge
    L.egg(8675, G - 160); L.egg(8925, G - 270)
    L.eggs(9690, 9820, G - 600, 2)
    L.decor(8450, 9500)
    # G: last hill and the house
    L.floor(9960, 10450)
    L.checkpoint(10010)
    L.ramp(10200, G, 250, G - 120)
    L.floor(10450, 10800, G - 120)
    L.egg(10620, G - 140)
    L.ramp(10800, G - 120, 200, G)
    L.floor(10800, 11800)
    L.egg(10900, G - 70)
    L.decor(10100, 11650)
    L.exit(11400)
    L.save(1)


# =====================================================================
# Chapter 2 - Crystal Caves: trampolines, levers and pillars; a lower
# corridor, a middle gallery and a crystal vault near the cave roof.
# =====================================================================
def chapter2():
    L = Level("Crystal Caves", "cave", 12400, 15)
    # A: first trampoline up to a ledge
    L.floor(0, 1500)
    L.rock(0, 0, 1500, G - 700)
    L.sign("up", 520)
    L.tramp(650, G)
    L.plat(800, G - 300, 300, 30)
    L.eggs(860, 1040, G - 330, 3)
    L.eggs(300, 450, G - 20, 2)
    L.decor(200, 1350)
    L.pit_spikes(1500, 1680)
    # B: lever on a high ledge opens the pillar in the low corridor
    L.floor(1680, 3300)
    L.rock(1680, 0, 1120, G - 760)
    L.checkpoint(1750)
    L.tramp(1900, G)
    L.plat(2050, G - 320, 260, 30)
    L.lever(2250, G - 320, 0)
    L.egg(2110, G - 350)
    L.rock(2800, 0, 450, G - 220)
    L.ceiling_spikes(2820, G - 220, 160)
    L.gate(3050, G - 220)
    L.eggs(2350, 2650, G - 20, 3)
    L.egg(2900, G - 20)
    L.decor(2500)
    # C: two trampolines to the middle gallery, a third one to the crystal vault
    L.floor(3300, 6300)
    L.rock(3250, 0, 1500, G - 1000)
    L.rock(4750, 0, 450, G - 1000)
    L.checkpoint(3350)
    L.tramp(3450, G)
    L.plat(3530, G - 300, 170, 30)
    L.tramp(3620, G - 300)
    L.rock(3750, G - 460, 1300, 60)            # middle gallery
    L.eggs(3850, 4250, G - 480, 3)
    L.tramp(4400, G - 460)
    L.plat(4560, G - 780, 220, 30)             # crystal vault ledge
    L.eggs(4610, 4730, G - 810, 2)
    L.saw(4850, G - 570)
    L.lever(5000, G - 460, 1)
    L.eggs(3850, 4450, G - 20, 3)              # lower corridor
    L.spikes(4300, G, 44)
    L.rock(5150, 0, 450, G - 220)
    L.gate(5350, G - 220)
    L.decor(4600)
    # D: "don't jump" corridor, then a trampoline over a wide spike pit
    L.checkpoint(5650)
    L.rock(5600, 0, 530, G - 190)
    L.ceiling_spikes(5780, G - 190, 320)
    L.eggs(5830, 6070, G - 20, 3)
    L.tramp(6210, G)
    L.rock(6130, 0, 1000, G - 900)
    L.pit_spikes(6300, 6630)
    # E: hidden crystal pocket and the third lever
    L.floor(6630, 8450)
    L.checkpoint(6680)
    L.plat(6820, G - 110, 170)
    L.tramp(6900, G - 110)
    L.rock(7100, G - 420, 420, 60)             # pocket floor
    L.rock(7050, 0, 520, G - 700)              # pocket roof
    L.eggs(7160, 7460, G - 440, 4)
    L.rock(7570, 0, 410, G - 760)
    L.tramp(7600, G)
    L.plat(7700, G - 300, 220, 30)
    L.lever(7860, G - 300, 2)
    L.rock(7980, 0, 450, G - 220)
    L.gate(8180, G - 220)
    L.decor(6750, 8350)
    # F: crystal stepping stones over a spike floor
    L.pit_spikes(8450, 8640)
    L.floor(8640, 12400)
    L.rock(8350, 0, 1250, G - 900)
    L.checkpoint(8690)
    L.spikes(8950, G, 600)
    L.plat(8900, G - 110, 140)
    L.plat(9130, G - 180, 140)
    L.plat(9360, G - 110, 140)
    L.egg(8970, G - 150); L.egg(9200, G - 220); L.egg(9430, G - 150)
    # G: the great shaft: climb to the high gallery, pull the last lever
    L.checkpoint(9700)
    L.rock(9600, 0, 1800, G - 1100)
    L.tramp(9850, G)
    L.plat(9950, G - 300, 180, 30)
    L.tramp(10050, G - 300)
    L.rock(10230, G - 600, 700, 60)            # high gallery
    L.eggs(10350, 10600, G - 620, 2)
    L.lever(10870, G - 600, 3)
    L.rock(11000, 0, 400, G - 220)
    L.gate(11200, G - 220)
    L.rock(11400, 0, 1000, G - 900)
    L.decor(10500, 11800)
    return L


# =====================================================================
# Chapter 3 - Frozen Falls: slippery ice, a water channel, wind shafts,
# a plateau and a high summit where the colour machine stands.
# =====================================================================
def chapter3():
    L = Level("Frozen Falls", "ice", 12600, 0, ice=True, exit_kind="stone")
    P, S = G - 300, G - 900
    # A: the ice slide
    L.floor(0, 1300)
    L.sign("right", 230)
    L.eggs(400, 1000, G - 20, 3)
    L.decor(180, 800)
    # B: water channel under the ice island, wind lifts you out
    L.floor(1300, 2100, G + 330)
    L.rock(1460, G - 80, 420, 250)
    L.water(1300, G + 200, 800, 130)
    L.eggs(1550, 1800, G + 195, 3)
    L.eggs(1550, 1750, G - 110, 2)
    L.wind(1920, G - 300, 140, 520)
    L.egg(1990, G - 150)
    # C: lever on a step, spiked corridor, pillar
    L.floor(2100, 3300)
    L.checkpoint(2150)
    L.plat(2200, G - 85, 140)
    L.lever(2270, G - 85, 0)
    L.rock(2500, 0, 700, G - 220)
    L.ceiling_spikes(2620, G - 220, 340)
    L.gate(3100, G - 220)
    L.eggs(2550, 3000, G - 20, 3)
    # D: gap, ice steps and a wind shaft to the plateau
    L.floor(3490, 4000)
    L.checkpoint(3530)
    L.rock(3650, G - 80, 120, 80)
    L.rock(3770, G - 160, 120, 160)
    L.wind(3890, G - 480, 110, 480)
    L.egg(3710, G - 110); L.egg(3830, G - 190); L.egg(3945, G - 330)
    # E: the plateau (lever for the summit pillar) and the climb to the summit
    L.floor(4000, 6300, P)
    L.checkpoint(4060, P)
    L.lever(4300, P, 1)
    L.eggs(4150, 4700, P - 20, 3)
    L.plat(4850, P - 110, 150)
    L.plat(5080, P - 220, 150)
    L.egg(4925, P - 150)
    L.wind(5300, S - 180, 120, (P - 200) - (S - 180))
    L.rock(5440, S, 1300, 80)                  # the summit
    L.eggs(5520, 5650, S - 20, 2)
    L.saw(5800, S - 120)
    L.rock(5950, 0, 300, S - 220)
    L.gate(6100, S - 220, S)
    L.machine(6550, S)
    L.egg(6000, P - 20)
    L.decor(4100, 4600, ground=P)
    # F: down the ramp and over the wind bridge
    L.ramp(6300, P, 500, G)
    L.floor(6300, 7400)
    L.checkpoint(7000)
    L.eggs(7100, 7300, G - 20, 2)
    L.wind(7550, G - 350, 200, 1100)
    L.egg(7650, G - 300)
    L.floor(7900, 8400)
    L.checkpoint(7950)
    # G: pool under a hanging ice pillar
    L.floor(8400, 8900, G + 300)
    L.water(8400, G + 20, 500, 280)
    L.rock(8550, 0, 200, G - 20)
    L.egg(8650, G + 15)
    # H: last hill, a wind secret and the stone sphere
    L.floor(8900, 10100)
    L.checkpoint(8950)
    L.ramp(9300, G, 300, G - 140)
    L.floor(9600, 10100, G - 140)
    L.eggs(9700, 10000, G - 160, 2)
    L.ramp(10100, G - 140, 300, G)
    L.floor(10100, 12600)
    L.wind(10600, G - 700, 110, 700)
    L.plat(10720, G - 560, 300, 30)
    L.eggs(10800, 10950, G - 600, 2)
    L.decor(9000, 11500)
    L.exit(12200)
    return L


# =====================================================================
# Chapter 4 - Ember Hollow: the stone skill, lava, a lake to dive, wind
# over lava and a summit with the last machine above the plateau.
# =====================================================================
def chapter4():
    L = Level("Ember Hollow", "dusk", 13000, 0)
    P, S = G - 280, G - 850
    # A: first rock pile (stone tutorial)
    L.floor(0, 1200)
    L.sign("right", 230)
    L.boulder(700)
    L.eggs(300, 500, G - 20, 2)
    L.egg(950, G - 20)
    L.decor(150, 1100)
    # B: the lake: dive under the wall as stone, float up as rubber
    L.floor(1200, 2000, G + 400)
    L.water(1200, G + 15, 800, 385)
    L.rock(1480, 0, 220, G + 250)
    L.eggs(1300, 1900, G + 380, 4)
    # C: wind to the lever ledge, a small lava pit and the first pillar
    L.floor(2000, 2600)
    L.checkpoint(2040)
    L.wind(2200, G - 440, 70, 440)
    L.plat(2300, G - 330, 260, 30)
    L.lever(2480, G - 330, 0)
    L.egg(2360, G - 360)
    L.floor(2600, 2760, G + 200)
    L.lava(2600, G + 10, 160, 190)
    L.floor(2760, 3200)
    L.rock(2900, 0, 300, G - 220)
    L.gate(3050, G - 220)
    L.egg(2850, G - 20)
    # D: second rock pile, lever on a step, spiked ceiling, second pillar
    L.floor(3380, 4700)
    L.checkpoint(3420)
    L.boulder(3550)
    L.plat(3750, G - 85, 130)
    L.lever(3815, G - 85, 1)
    L.rock(3950, 0, 400, G - 190)
    L.ceiling_spikes(3980, G - 190, 300)
    L.gate(4300, G - 190)
    L.eggs(3450, 3720, G - 20, 2)
    L.eggs(4000, 4250, G - 20, 2)
    L.egg(4500, G - 20)
    # E: wind carries the rubber ball over a lava pit
    L.floor(4700, 5050, G + 300)
    L.lava(4700, G + 40, 350, 260)
    L.wind(4700, G - 370, 350, 600)
    L.eggs(4800, 4950, G - 300, 2)
    # F: steps to the plateau; the lever under the summit; wind up to the summit
    L.floor(5050, 5600)
    L.checkpoint(5090)
    L.rock(5300, G - 90, 140, 90)
    L.rock(5440, G - 180, 160, 180)
    L.egg(5370, G - 120); L.egg(5520, G - 210)
    L.floor(5600, 8000, P)
    L.checkpoint(5660, P)
    L.boulder(5850, P)
    L.saw(6150, P - 150)
    L.eggs(5980, 6080, P - 20, 2)
    L.plat(6300, P - 110, 130)
    L.plat(6470, P - 220, 130)
    L.wind(6640, S - 180, 120, (P - 200) - (S - 180))
    L.rock(6780, S, 1300, 80)                  # the summit
    L.lever(7100, P, 2)                        # under the summit
    L.egg(7300, P - 20)
    L.eggs(6900, 7000, S - 20, 2)
    L.boulder(7150, S)
    L.rock(7350, 0, 300, S - 220)
    L.gate(7480, S - 220, S)
    L.machine(7750, S)
    L.decor(5700, ground=P)
    # G: down the ramp and over the lava river on stepping stones
    L.ramp(8000, P, 400, G)
    L.floor(8000, 9600)
    L.checkpoint(8860)
    L.eggs(9000, 9400, G - 20, 2)
    L.floor(9600, 10300, G + 300)
    L.lava(9600, G + 20, 700, 280)
    L.plat(9700, G - 60, 120)
    L.plat(9920, G - 100, 120)
    L.plat(10140, G - 60, 120)
    L.egg(9760, G - 100); L.egg(9980, G - 140); L.egg(10200, G - 100)
    # H: the way home with a last wind secret
    L.floor(10300, 13000)
    L.checkpoint(10350)
    L.wind(11500, G - 700, 110, 700)
    L.plat(11620, G - 560, 300, 30)
    L.eggs(11700, 11850, G - 600, 2)
    L.decor(10500, 11000, 12800)
    L.exit(12600)
    L.save(3)


def shift(d, dx):
    """Move every object of a level dict dx pixels to the right."""
    for key in ("platforms", "hazards", "water", "wind", "lava", "rocks", "gates", "orbs",
                "checkpoints", "decor", "trampolines", "levers", "saws"):
        for item in d.get(key, []):
            item[0] += dx
    for item in d.get("terrain", []) + d.get("signs", []):
        item[1] += dx
    for key in ("factory_target", "factory_block", "exit", "spawn"):
        if key in d:
            d[key][0] += dx


def chapter2_merged():
    """Chapter 2: the crystal caves lead out onto the frozen falls (one long stage)."""
    caves, ice = chapter2().d, chapter3().d
    border = caves["world"]["w"]
    shift(ice, border)
    for key, value in ice.items():
        if isinstance(value, list) and key in caves and key not in ("spawn", "exit"):
            # Lever -> gate links: the ice gates come after the cave gates.
            if key == "levers":
                value = [[x, y, gi + len(caves["gates"])] for x, y, gi in value]
            caves[key] += value
    for key in ("factory_target", "factory_block", "exit"):
        caves[key] = ice[key]
    caves.update(name="Caves & Frozen Falls", required=30, exit_kind="stone",
                 zones=[[0, "cave", False], [border, "ice", True]])
    caves["world"]["w"] = border + ice["world"]["w"]
    caves["checkpoints"].append([border + 100, G])
    L = Level("", "cave", 0, 0)
    L.d = caves
    L.save(2, eggs=60)


if __name__ == "__main__":
    chapter1(); chapter2_merged(); chapter4()
