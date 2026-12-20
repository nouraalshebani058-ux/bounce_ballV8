import math, random, json, pygame
from pathlib import Path
from settings import TITLE, WIDTH, HEIGHT, FPS
from engine.camera import Camera
from engine.audio import Audio
from engine.assets import optional_image, image
from engine.stage_manager import StageManager
from engine.physics import circle_rect
from entities.player import Player
from entities.collectibles import Collectible
from ui.hud import text, panel

class Game:
    def __init__(self):
        pygame.init()
        try: pygame.mixer.init()
        except pygame.error: pass
        self.screen=pygame.display.set_mode((WIDTH,HEIGHT),pygame.RESIZABLE)
        pygame.display.set_caption(TITLE); self.clock=pygame.time.Clock()
        self.font=pygame.font.SysFont('verdana',18,bold=True); self.small=pygame.font.SysFont('verdana',14)
        self.big=pygame.font.SysFont('verdana',43,bold=True)
        self.settings=self.read_settings(); self.audio=Audio(self.settings); self.stages=StageManager(); self.camera=Camera(WIDTH,HEIGHT)
        self.state='menu'; self.chapter_index=0; self.stage=1; self.best_collected={1:0,2:0,3:0,4:0}; self.unlocked=self.read_progress(); self.menu_sel=0; self.elapsed=0
        self._scaled_cache={}; self._background_cache={}; self._accumulator=0.0
        # Runtime artwork is loaded from the supplied, transparent PNG cut-outs.
        # The source folder is intentionally spelled proocesed_pics in the archive.
        self.assets={
            'background':optional_image('background/background1.png','background/background1.jpeg'),
            'orb':optional_image('processed/egg_point.png','proocesed_pics/egg_point.png'),
            'ground':optional_image('processed/ground_stright.png','proocesed_pics/ground_stright.png'),
            'ground_top':optional_image('processed/ground_top.png'),
            'ground_bottom':optional_image('processed/ground_bottom.png'),
            'checkpoint_down':optional_image('processed/down_arrow.png'),
            # Checkpoint marker: the supplied wooden SAVE sign.
            'checkpoint_sign':optional_image('processed/savesing.png'),
            'slope_up':optional_image('processed/ground_Upward_slope.png','proocesed_pics/ground_Upward_slope.png'),
            'slope_down':optional_image('processed/ground_Speed_down.png','proocesed_pics/ground_Speed_down.png'),
            'speed_bump':optional_image('processed/ground_Speed_bump.png','proocesed_pics/ground_Speed_bump.png'),
            'going_up':optional_image('processed/ground_going_up.png','proocesed_pics/ground_going_up.png'),
            'grass':optional_image('processed/grass_platform.png'),
            'float':optional_image('processed/floating_platform.png'),
            'platform':optional_image('processed/Green_Platform.png','proocesed_pics/Green_Platform.png'),
            'trampoline':optional_image('processed/trampoline.png','proocesed_pics/jumping_normal.png'),
            'pressed':optional_image('processed/trampoline_pressed.png','proocesed_pics/jumping_squezid.png'),
            'shrub':optional_image('processed/shrub.png','processed/Green_shrub.png','proocesed_pics/Green_shrub.png'),
            'white_plant':optional_image('processed/white_plant.png','proocesed_pics/white_plant.png'),
            'red_plant':optional_image('processed/red_plant.png','proocesed_pics/red_plant.png'),
            'factory':optional_image('processed/factory.png','proocesed_pics/factor.png'),
            'factory_damaged':optional_image('proocesed_pics/dameged_factor.png','processed/factory_damaged.png'),
            'knife':optional_image('processed/knife_ground.png','proocesed_pics/knife_ground.png'),
            'exit':optional_image('processed/end_house.png','proocesed_pics/end_house.png'),
            'normal':optional_image('processed/ball_normal.png','proocesed_pics/normal.png'),
            'open_eyes':optional_image('processed/player.png','proocesed_pics/open_eyes.png'),
            'happy':optional_image('processed/happy.png','proocesed_pics/happy_ball.png'),
            'hurt':optional_image('processed/hurt.png','proocesed_pics/ball_hurted.png'),
            'dizzy':optional_image('processed/dizzy.png','proocesed_pics/dizzy_ball.png'),
            # New game UI artwork (transparent PNGs).
            'pause_panel':optional_image('ui/Pause_Panel.png'),
            'main_menu_button':optional_image('ui/Main_Menu_Button.png'),
            'resume_game_button':optional_image('ui/Resume_Game_Button.png'),
            'restart_game_button':optional_image('ui/Restart_Game_Button.png'),
            'game_frame':optional_image('ui/Game_Frame.png'),
            'egg_ui':optional_image('processed/egg_point.png','proocesed_pics/egg_point.png','ui/egg_point.png'),
            'main_page':optional_image('proocesed_pics/main_page.png'),
            'pages':optional_image('proocesed_pics/pages.png'),
            'logo':optional_image('proocesed_pics/logo.png'),
            'play_icon':optional_image('proocesed_pics/icon_play.png'),
            'settings_icon':optional_image('proocesed_pics/sitting_icon.png'),
            'exit_icon':optional_image('proocesed_pics/exite_icon.png'),
            'left_arrow':optional_image('proocesed_pics/left_arrow.png'),
            'right_arrow':optional_image('proocesed_pics/right_arrow.png'),
            'checkpoint':optional_image('processed/down_arrow.png','proocesed_pics/left_arrow.png'),
            'sign_down':optional_image('proocesed_pics/sings_down.png'),
            'sign_up':optional_image('proocesed_pics/sings_up.png'),
            'sign_left':optional_image('proocesed_pics/sings_left.png'),
            'sign_right':optional_image('proocesed_pics/sings_right.png'),
            'chapter1':optional_image('preview_game/in_game_chapter1.png','preview_game/chapter1_previwo.png'),
            'chapter2':optional_image('preview_game/#U0634#U0643#U0644 #U0627#U0644#U0634#U0627#U0628#U062a#U0631 #U0627#U0644#U062b#U0627#U0646#U064a .jpeg','preview_game/in_game_chapter1.png'),
            'chapter3':optional_image('preview_game/in_game_chapter3.png','preview_game/#U0627#U0644#U0634#U0627#U0628#U062a#U0631 #U0627#U0644#U062b#U0627#U0644#U062b.jpeg'),
            'chapter3_preview':optional_image('preview_game/in_game_chapter3.png'),
            # Lever switches and the red gate pillars they open.
            'lever_up':optional_image('proocesed_pics/Lever_Sprite_up.png'),
            'lever_down':optional_image('proocesed_pics/Lever_Sprite_down.png'),
            'pillar':optional_image('proocesed_pics/Pillar_Sprite.png'),
            # Stone skill: the sphere found at the end of chapter 3 and the rock piles it smashes.
            'stone_sphere':optional_image('proocesed_pics/Stone_Sphere.png'),
            'rock_pile':optional_image('proocesed_pics/Rock_Pile.png'),
            'rock_rubble':optional_image('proocesed_pics/Rock_Pile_fall.png'),
            'steel_spike':optional_image('proocesed_pics/Steel_Spike.png'),
            'purple_ground':optional_image('proocesed_pics/Purple_Grass_and_Earth.png'),
            'prop_sheet':optional_image('proocesed_pics/Colorful_Fantasy_Platformer.png')}
        self.spike_art=self.clean_cutout(self.assets.get('steel_spike'))
        self.props=self.cut_props(self.assets.get('prop_sheet'))
        self.purple_top,self.purple_body,self.purple_strip=self.cut_purple_ground(self.assets.get('purple_ground'))
        self.stone_skill=False; self._stone_key_down=False; self.swim_cooldown=0.0
        # The supplied down-arrow is already oriented correctly for a checkpoint marker.
        self.particles=[]; self.load_stage(1)

    @property
    def settings_file(self):
        return Path(__file__).resolve().parent.parent / 'settings.json'

    def read_settings(self):
        defaults = {'music_enabled': True, 'sfx_enabled': True,
                    'music_volume': 0.42, 'sfx_volume': 0.75}
        try:
            data = json.loads(self.settings_file.read_text(encoding='utf8'))
            if isinstance(data, dict):
                defaults.update(data)
        except (OSError, ValueError, TypeError):
            pass
        for key in ('music_volume', 'sfx_volume'):
            try: defaults[key] = max(0.0, min(1.0, float(defaults[key])))
            except (TypeError, ValueError): defaults[key] = 0.0
        defaults['music_enabled'] = bool(defaults['music_enabled'])
        defaults['sfx_enabled'] = bool(defaults['sfx_enabled'])
        return defaults

    def save_settings(self):
        self.settings = {
            'music_enabled': self.audio.music_enabled,
            'sfx_enabled': self.audio.sfx_enabled,
            'music_volume': round(self.audio.music_volume, 3),
            'sfx_volume': round(self.audio.sfx_volume, 3),
        }
        try:
            self.settings_file.write_text(json.dumps(self.settings, indent=2), encoding='utf8')
        except OSError:
            self.notice = 'Settings could not be saved.'
            self.notice_timer = 2.0

    def change_setting_volume(self, setting, delta):
        if setting == 'music':
            self.audio.set_music_volume(self.audio.music_volume + delta)
        elif setting == 'sfx':
            self.audio.set_sfx_volume(self.audio.sfx_volume + delta)
        self.save_settings()

    def trimmed(self, asset, min_alpha=128):
        if asset is None: return None
        key=('trimmed', id(asset), min_alpha)
        if key not in self._scaled_cache:
            bounds=asset.get_bounding_rect(min_alpha=min_alpha)
            self._scaled_cache[key]=asset.subsurface(bounds).copy() if bounds.width and bounds.height else asset
        return self._scaled_cache[key]

    # knife_ground cut-out: tallest spike tip at row 2, base plate bottom at
    # row 212 (of 216). The collision rectangle covers the lower 90% of the
    # visible spike height, leaving only the needle-thin tips outside it.
    SPIKE_TIP_ROW, SPIKE_BASE_ROW, SPIKE_HITBOX_FRACTION = 2, 212, 0.90
    # Chapter 3 moving saws (world x); shared by drawing and hit detection.
    STAGE3_SAW_X = (2140, 4080, 5760)

    def spike_tile(self, knife, w, h):
        """Return (scaled tile, tile count, px above ground to blit) for a hazard rect."""
        key = ('spike_tile', id(knife), int(w), int(h))
        if key not in self._scaled_cache:
            src_h = knife.get_height()
            visible = h / self.SPIKE_HITBOX_FRACTION
            tile_h = max(1, round(visible * src_h / (self.SPIKE_BASE_ROW - self.SPIKE_TIP_ROW)))
            natural_w = tile_h * knife.get_width() / src_h
            tiles = max(1, round(w / natural_w))
            tile_w = max(1, math.ceil(w / tiles) + 1)
            tile = pygame.transform.smoothscale(knife, (tile_w, tile_h))
            top_off = round(self.SPIKE_BASE_ROW * tile_h / src_h) - 1
            self._scaled_cache[key] = (tile, tiles, top_off)
        return self._scaled_cache[key]

    def bowl_body(self, asset):
        """Return (body, rim_left, rim_right) for the supplied bowl cut-out.

        The source image carries a transparent right margin with a few stray
        pixels; the body is the widest run of solid columns. The rims are the
        highest grass columns in each half, measured from the alpha mask.
        """
        key = ('bowl_body', id(asset))
        if key not in self._scaled_cache:
            mask = pygame.mask.from_surface(asset, 128)
            w, h = asset.get_size()
            counts, tops = [], []
            for cx in range(w):
                rows = [cy for cy in range(h) if mask.get_at((cx, cy))]
                counts.append(len(rows))
                tops.append(rows[0] if rows else h)
            best, start = (0, 0), None
            for cx in range(w + 1):
                solid = cx < w and counts[cx] >= 15
                if solid and start is None:
                    start = cx
                elif not solid and start is not None:
                    if cx - start > best[1] - best[0]:
                        best = (start, cx)
                    start = None
            left, right = best
            mid = (left + right) // 2
            rim_l = min(range(left, mid), key=lambda c: (tops[c], -c)) - left
            rim_r = min(range(mid, right), key=lambda c: (tops[c], c)) - left
            bounds = asset.get_bounding_rect(min_alpha=1)
            body = asset.subsurface(pygame.Rect(left, bounds.top, right - left, bounds.height)).copy()
            self._scaled_cache[key] = (body, rim_l, rim_r)
        return self._scaled_cache[key]

    def read_progress(self):
        # Progress is intentionally session-only: closing the game resets unlocks,
        # collectibles and checkpoints. User settings remain persistent separately.
        self.best_collected = {1: 0, 2: 0, 3: 0, 4: 0}
        self.saved_checkpoints = {}
        return 1

    def save_progress(self):
        # Deliberately do not write gameplay progress to disk.
        return

    def scaled(self, asset, size):
        if asset is None: return None
        key=(id(asset),tuple(size))
        if key not in self._scaled_cache:
            self._scaled_cache[key]=pygame.transform.smoothscale(asset,size)
        return self._scaled_cache[key]

    def cover(self, asset, size):
        if asset is None: return None
        w,h=size; scale=max(w/asset.get_width(),h/asset.get_height())
        sw,sh=max(w,round(asset.get_width()*scale)),max(h,round(asset.get_height()*scale))
        key=('cover',id(asset),tuple(size))
        if key not in self._scaled_cache:
            enlarged=pygame.transform.smoothscale(asset,(sw,sh))
            left=(sw-w)//2; top=(sh-h)//2
            self._scaled_cache[key]=enlarged.subsurface((left,top,w,h)).copy()
        return self._scaled_cache[key]

    def load_stage(self,number):
        self.stage=max(1,min(self.LAST_STAGE,number)); self.data=self.stages.load(self.stage)
        self.world_w=self.data['world']['w']; self.world_h=self.data['world']['h']
        self.platforms=self.data['platforms']; self.player=Player(*self.data['spawn'])
        self.orbs=[Collectible(x,y) for x,y in self.data['orbs']]
        self.keys=[{'x':x,'y':y,'taken':False} for x,y in self.data.get('keys',[])]
        self.has_key=False
        self.collected=min(len(self.orbs),int(self.best_collected.get(self.stage,0)));
        for orb in self.orbs[:self.collected]: orb.collected=True
        self.checkpoint=list(self.saved_checkpoints.get(str(self.stage),self.data['spawn'])); self.checkpoint[0]=max(30,min(self.world_w-30,float(self.checkpoint[0]))); self.checkpoint[1]=max(30,min(self.world_h-30,float(self.checkpoint[1]))); self.deaths=0
        self.factory_damaged=False; self.factory_damage_timer=0.0; self.color_drain=0.0
        self.tramp_active={i:0.0 for i,_ in enumerate(self.data['trampolines'])}
        # Lever / gate pairs: each lever [x, ground_y, gate_index] opens one pillar gate.
        self.levers=[{'x':float(l[0]),'y':float(l[1]),'gate':int(l[2]),'pulled':False} for l in self.data.get('levers',[])]
        self.gates=[{'rect':list(g),'open':0.0,'opening':False} for g in self.data.get('gates',[])]
        # Water pools, wind columns and breakable rock piles ([x, y, w, h] each).
        self.normalise_spikes()
        self.waters=[pygame.Rect(r) for r in self.data.get('water',[])]
        self.lavas=[pygame.Rect(r) for r in self.data.get('lava',[])]
        self.winds=[pygame.Rect(r) for r in self.data.get('wind',[])]
        self.rocks=[{'rect':pygame.Rect(r),'broken':False} for r in self.data.get('rocks',[])]
        self.swim_cooldown=0.0
        if self.stage>=self.STONE_STAGE:
            self.stone_skill=True
            self.notice='Press E to turn into a stone ball and smash the rock piles!'; self.notice_timer=4.0
        self.camera.x=self.camera.y=0; self.elapsed=0; self.particles=[]
        self.audio.stop_music()

    def draw_background(self):
        s=self.screen; w,h=s.get_size(); theme=self.data['theme']
        if theme!='factory':
            key=(theme,w,h)
            bg=self._background_cache.get(key)
            if bg is None:
                top,bot={'forest':((79,174,219),(206,232,172)),'cave':((10,14,36),(44,30,72)),
                         'ice':((150,200,240),(235,245,255))}.get(theme,((35,105,126),(90,145,92)))
                bg=pygame.Surface((w,h)).convert()
                for y in range(h):
                    t=y/max(1,h-1)
                    col=tuple(int(top[i]*(1-t)+bot[i]*t) for i in range(3))
                    pygame.draw.line(bg,col,(0,y),(w,y))
                if self.assets['background']:
                    bg.blit(self.cover(self.assets['background'],(w,h)),(0,0))
                    tint=pygame.Surface((w,h),pygame.SRCALPHA)
                    tint.fill({'deep_forest':(15,55,25,65),'dusk':(150,70,140,70),'cave':(8,10,34,200),
                               'ice':(225,240,255,110)}.get(theme,(255,255,255,12)))
                    bg.blit(tint,(0,0))
                self._background_cache[key]=bg
            s.blit(bg,(0,0))
        else:
            key=('factory',w,h)
            base=self._background_cache.get(key)
            if base is None:
                top,bot=(31,30,39),(111,54,35)
                base=pygame.Surface((w,h)).convert()
                for y in range(h):
                    t=y/max(1,h-1); col=tuple(int(top[i]*(1-t)+bot[i]*t) for i in range(3))
                    pygame.draw.line(base,col,(0,y),(w,y))
                self._background_cache[key]=base
            s.blit(base,(0,0))
            for i in range(8):
                x=(i*180-int(self.camera.x*.25))%(w+180)-90; base=int(h*.65)
                pygame.draw.rect(s,(47,43,47),(x,base-80-(i%3)*35,95,h-base+100))
                pygame.draw.rect(s,(85,53,43),(x+14,base-100-(i%3)*35,15,90))
                pygame.draw.circle(s,(180,70,31),(x+48,base-32),18)
                pygame.draw.circle(s,(255,127,48),(x+48,base-32),8)
            for i in range(5):
                x=(i*250-int(self.camera.x*.4))%(w+250)-80
                pygame.draw.line(s,(104,69,57),(x,50),(x+110,50),9)
                pygame.draw.line(s,(104,69,57),(x+110,50),(x+110,120),9)

    def draw_platform(self, p):
        if len(p) > 4 and p[4] == 'rock':
            return self.draw_cave(p)
        x, y, w, h = p[:4]
        sx, sy = int(x-self.camera.x), int(y-self.camera.y)
        rect = pygame.Rect(sx, sy, w, h)
        if not rect.colliderect(self.screen.get_rect()):
            return
        # A bowl (speed_down) is a hollow in the floor: inside its rim span the
        # floor art is only drawn below the bowl's grass line, so the dip shows
        # open air instead of the flat ground band. Collision is unchanged.
        dips = []
        if h > 60:
            for item in self.data.get('terrain', []):
                if item[0] in ('slope_down', 'speed_down') and item[1] < x + w and item[1] + item[3] > x:
                    dips.append(item)
        if not dips:
            self._draw_platform_art(p, sx, sy, w, h, rect)
            return
        old_clip = self.screen.get_clip()
        from engine.terrain import surface_y
        cursor = sx
        for item in sorted(dips, key=lambda it: it[1]):
            dx0 = int(item[1] - self.camera.x)
            dx1 = int(item[1] + item[3] - self.camera.x)
            if dx0 > cursor:
                self.screen.set_clip(pygame.Rect(cursor, sy, dx0 - cursor, h).clip(old_clip))
                self._draw_platform_art(p, sx, sy, w, h, rect)
            for cx in range(max(dx0, sx), min(dx1, sx + w), 2):
                top = int(surface_y(item, cx + self.camera.x) - self.camera.y)
                self.screen.set_clip(pygame.Rect(cx, top, 2, sy + h - top).clip(old_clip))
                self._draw_platform_art(p, sx, sy, w, h, rect)
            cursor = max(cursor, dx1)
        if cursor < sx + w:
            self.screen.set_clip(pygame.Rect(cursor, sy, sx + w - cursor, h).clip(old_clip))
            self._draw_platform_art(p, sx, sy, w, h, rect)
        self.screen.set_clip(old_clip)

    CAVE_COLOURS = {   # body, outline, hole, top edge
        'forest': ((22, 72, 42), (10, 38, 22), (14, 52, 30), (126, 214, 70)),
        'deep_forest': ((20, 62, 38), (8, 32, 20), (12, 46, 27), (110, 196, 64)),
        'dusk': ((70, 40, 74), (36, 18, 40), (54, 29, 58), (205, 140, 225)),
        'cave': ((36, 42, 82), (14, 16, 40), (26, 30, 62), (96, 226, 236)),
        'ice': ((92, 126, 168), (40, 60, 92), (74, 104, 144), (238, 247, 255)),
        'factory': ((60, 58, 62), (30, 28, 32), (44, 42, 46), (160, 110, 80)),
    }

    # ------------------------------------------------------------ supplied artwork
    SPIKE_VISUAL_H = 38       # on-screen height of one Steel_Spike
    SPIKE_HIT_H = 30          # collision height: the needle tip stays forgiving

    @staticmethod
    def clean_cutout(surf, min_alpha=110, keep=0.04):
        """Crop to the solid art and drop soft glow pixels and stray specks."""
        if surf is None:
            return None
        mask = pygame.mask.from_surface(surf, min_alpha)
        parts = mask.connected_components()
        if not parts:
            return None
        biggest = max(p.count() for p in parts)
        solid = pygame.mask.Mask(surf.get_size())
        for part in parts:
            if part.count() >= biggest * keep:
                solid.draw(part, (0, 0))
        # Keep the colours; the solid mask only limits the alpha channel.
        alpha = solid.to_surface(setcolor=(255, 255, 255, 255), unsetcolor=(255, 255, 255, 0))
        out = surf.copy(); out.blit(alpha, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
        bounds = solid.get_bounding_rects()
        box = bounds[0].unionall(bounds[1:]) if bounds else out.get_rect()
        return out.subsurface(box).copy()

    # Named pieces of Colorful_Fantasy_Platformer.png (x, y, w, h, on-screen height).
    PROP_RECTS = {
        'mush_blue_big': (9, 49, 319, 350, 170), 'mush_pink_big': (480, 76, 279, 324, 160),
        'tree_teal': (769, 20, 308, 388, 230), 'tree_dead': (1082, 48, 262, 362, 220),
        'cactus': (1325, 162, 204, 246, 110), 'mush_blue': (315, 209, 180, 189, 90),
        'mush_pink': (732, 235, 151, 164, 82), 'crystal_blue': (14, 429, 172, 183, 86),
        'crystal_purple': (221, 418, 187, 193, 92), 'crystal_green': (450, 439, 147, 172, 80),
        'crystal_orange': (643, 454, 143, 155, 74), 'boulder': (827, 466, 134, 133, 62),
        'plant_purple': (1164, 455, 132, 165, 80), 'plant_teal': (1321, 485, 97, 133, 66),
        'plant_pink': (1431, 501, 94, 116, 60), 'grass1': (15, 654, 163, 119, 48),
        'grass2': (207, 662, 161, 108, 44), 'berries_blue': (398, 649, 145, 125, 72),
        'bush': (690, 660, 204, 125, 72), 'bush_berry': (912, 687, 150, 97, 60),
        'flower': (1090, 662, 124, 124, 70), 'vine': (1241, 654, 146, 149, 78),
        'leafy': (1400, 675, 125, 122, 62), 'swirl': (18, 833, 177, 171, 92),
        'mush_cluster': (215, 816, 166, 189, 96), 'coral': (413, 799, 194, 205, 110),
        'crystal_small': (640, 857, 108, 145, 70), 'ruin': (1078, 823, 107, 183, 100),
        'stone': (1301, 903, 92, 101, 46),
    }
    PROP_SETS = {
        'forest': ('tree_teal', 'bush', 'flower', 'grass1', 'bush_berry', 'vine', 'berries_blue',
                   'leafy', 'mush_blue', 'grass2', 'boulder', 'mush_pink'),
        'deep_forest': ('tree_teal', 'mush_blue_big', 'bush', 'plant_teal', 'leafy', 'mush_blue',
                        'vine', 'grass1', 'crystal_green', 'stone'),
        'cave': ('crystal_blue', 'mush_blue', 'crystal_purple', 'crystal_small', 'mush_blue_big',
                 'crystal_green', 'plant_teal', 'boulder', 'mush_pink', 'stone'),
        'ice': ('crystal_blue', 'tree_dead', 'stone', 'crystal_small', 'boulder', 'ruin',
                'plant_teal', 'crystal_green'),
        'dusk': ('mush_pink_big', 'tree_dead', 'crystal_purple', 'swirl', 'coral', 'mush_cluster',
                 'plant_purple', 'crystal_blue', 'mush_blue_big', 'plant_pink', 'ruin', 'crystal_small'),
    }

    def cut_props(self, sheet):
        props = {}
        if sheet is None:
            return props
        for name, (x, y, w, h, _) in self.PROP_RECTS.items():
            piece = self.clean_cutout(sheet.subsurface(pygame.Rect(x, y, w, h)).copy(), min_alpha=200, keep=0.03)
            if piece: props[name] = piece
        return props

    def draw_prop(self, x, ground_y, index):
        names = self.PROP_SETS.get(self.data.get('theme'), self.PROP_SETS['forest'])
        name = names[(index * 5 + self.stage) % len(names)]
        art = self.props.get(name)
        if art is None:
            return
        h = self.PROP_RECTS[name][4]
        w = max(1, round(h * art.get_width() / art.get_height()))
        spr = self.scaled(art, (w, h))
        self.screen.blit(spr, spr.get_rect(midbottom=(x, ground_y)))

    def cut_purple_ground(self, img):
        """Purple_Grass_and_Earth.png holds a thin grass strip (rows 65-177) and a ground block (rows 361-708)."""
        if img is None:
            return None, None, None
        strip = self.clean_cutout(img.subsurface(pygame.Rect(40, 60, 2000, 125)).copy(), 60)
        block = img.subsurface(pygame.Rect(70, 361, 1940, 348)).copy()
        top = block.subsurface(pygame.Rect(0, 0, 1940, 170)).copy()
        body = block.subsurface(pygame.Rect(0, 170, 1940, 150)).copy()
        return top, body, strip

    def tile_row(self, art, sx, sy, w, h):
        """Repeat a strip horizontally at height h, clipped to width w."""
        tw = max(1, round(h * art.get_width() / art.get_height()))
        tile = self.scaled(art, (tw, h))
        old = self.screen.get_clip()
        self.screen.set_clip(pygame.Rect(sx, sy, w, h).clip(old))
        for xx in range(sx, sx + w, tw - 2):
            self.screen.blit(tile, (xx, sy))
        self.screen.set_clip(old)

    def draw_purple_platform(self, sx, sy, w, h):
        if h <= 60:
            self.tile_row(self.purple_strip, sx - 6, sy - 10, w + 12, max(30, h + 14))
            return
        top_h = 120
        body_top = sy + top_h - 34
        old = self.screen.get_clip()
        self.screen.set_clip(pygame.Rect(sx, body_top, w, sy + h - body_top).clip(old))
        bw = max(1, round(self.purple_body.get_width() * 0.62))
        body = self.scaled(self.purple_body, (bw, max(1, sy + h - body_top)))
        for xx in range(sx, sx + w, bw - 2):
            self.screen.blit(body, (xx, body_top))
        self.screen.set_clip(old)
        self.tile_row(self.purple_top, sx, sy - 18, w, top_h)

    RAMP_COLOURS = {   # earth, surface line
        'forest': ((96, 62, 38), (118, 196, 62)), 'deep_forest': ((80, 54, 34), (96, 170, 60)),
        'cave': ((36, 42, 82), (96, 226, 236)), 'ice': ((96, 128, 168), (238, 247, 255)),
        'dusk': ((66, 38, 40), (205, 130, 230)), 'factory': ((60, 58, 62), (160, 110, 80)),
    }

    def draw_ramp(self, item):
        _, x, y0, w, y1 = item[:5]
        sx = int(x - self.camera.x)
        if sx > self.screen.get_width() or sx + w < 0:
            return
        earth, line = self.RAMP_COLOURS.get(self.data.get('theme'), self.RAMP_COLOURS['forest'])
        low = max(y0, y1)
        top_l, top_r = (sx, int(y0 - self.camera.y)), (sx + int(w), int(y1 - self.camera.y))
        base = int(low - self.camera.y) + 140
        pygame.draw.polygon(self.screen, earth, [top_l, top_r, (top_r[0], base), (top_l[0], base)])
        pygame.draw.line(self.screen, tuple(max(0, c - 40) for c in earth), (top_l[0], top_l[1] + 22), (top_r[0], top_r[1] + 22), 6)
        pygame.draw.line(self.screen, line, (top_l[0], top_l[1] + 3), (top_r[0], top_r[1] + 3), 10)
        for i in range(0, int(w), 14):
            t = i / max(1, w); px = sx + i; py = top_l[1] + (top_r[1] - top_l[1]) * t
            pygame.draw.circle(self.screen, line, (int(px), int(py) + 7), 4)

    def draw_ice_platform(self, sx, sy, w, h):
        if getattr(self, '_ice_top', None) is None and self.assets.get('ground_top'):
            def frost(img):
                if img is None: return None
                out = img.copy(); out.fill((165, 200, 250), special_flags=pygame.BLEND_RGB_MULT)
                out.fill((40, 48, 64), special_flags=pygame.BLEND_RGB_ADD); return out
            self._ice_top = frost(self.assets.get('ground_top'))
            self._ice_bottom = frost(self.assets.get('ground_bottom'))
        if h > 60 and getattr(self, '_ice_top', None) is not None:
            top_h = min(132, max(78, h // 3))
            self.screen.blit(self.scaled(self._ice_top, (max(1, w), top_h)), (sx, sy))
            if self._ice_bottom is not None:
                self.screen.blit(self.scaled(self._ice_bottom, (max(1, w), max(1, h - top_h + 3))), (sx, sy + top_h - 3))
        else:
            self.screen.blit(self.cave_surface(w, max(h, 22)), (sx, sy))
        # Snow cap along the walkable surface.
        pygame.draw.rect(self.screen, (246, 250, 255), (sx, sy - 3, w, 11), border_radius=5)
        for xx in range(sx + 6, sx + w - 4, 16):
            pygame.draw.circle(self.screen, (246, 250, 255), (xx, sy + 7 + (xx // 16) % 3 * 2), 6)

    def draw_lava(self):
        if not getattr(self, 'lavas', None):
            return
        for l in self.lavas:
            sx, sy = l.x - int(self.camera.x), l.y - int(self.camera.y)
            if sx > self.screen.get_width() or sx + l.w < 0:
                continue
            pts = [(sx, sy + l.h)]
            for xx in range(0, l.w + 1, 8):
                pts.append((sx + xx, sy + 5 * math.sin(self.elapsed * 3.1 + (l.x + xx) * 0.05)))
            pts.append((sx + l.w, sy + l.h))
            pygame.draw.polygon(self.screen, (214, 64, 24), pts)
            pygame.draw.rect(self.screen, (150, 30, 18), (sx, sy + 26, l.w, max(0, l.h - 26)))
            pygame.draw.lines(self.screen, (255, 196, 80), False, pts[1:-1], 4)
            for i in range(max(2, l.w // 70)):
                seed = i * 37.9 + l.x
                bx = sx + (seed * 5.3) % max(1, l.w); ph = (self.elapsed * 1.3 + seed) % 1.0
                pygame.draw.circle(self.screen, (255, 150, 60), (int(bx), int(sy + 14 - ph * 12)), int(3 + ph * 5), 2)

    def normalise_spikes(self):
        """Give every spike rectangle the height of the Steel_Spike art (ground line / ceiling kept)."""
        fixed = []
        for hz in self.data.get('hazards', []):
            x, y, w, h = hz[:4]
            down = len(hz) > 4 and hz[4] == 'down'
            if self.spike_art:
                if down: hz = [x, y, w, self.SPIKE_HIT_H, 'down']
                else: hz = [x, y + h - self.SPIKE_HIT_H, w, self.SPIKE_HIT_H]
            fixed.append(hz)
        self.data['hazards'] = fixed

    def draw_spike_row(self, sx, sy, w, h, down):
        art = self.spike_art
        vis_h = self.SPIKE_VISUAL_H
        natural_w = vis_h * art.get_width() / art.get_height()
        count = max(1, round(w / natural_w))
        sw = max(1, math.ceil(w / count))
        key = ('steel', sw, vis_h, down)
        tile = self._scaled_cache.get(key)
        if tile is None:
            tile = pygame.transform.smoothscale(art, (sw, vis_h))
            if not down: tile = pygame.transform.flip(tile, False, True)   # the art points down
            self._scaled_cache[key] = tile
        y = sy if down else sy + h - vis_h + 2
        for i in range(count):
            self.screen.blit(tile, (sx + round(i * w / count), y))

    def cave_surface(self, w, h):
        """Solid rock mass (ceilings, walls, islands) in the theme colours, cached per size."""
        theme = self.data.get('theme', 'forest')
        key = ('cave', theme, int(w), int(h))
        surf = self._scaled_cache.get(key)
        if surf is None:
            body, edge, hole, top = self.CAVE_COLOURS.get(theme, self.CAVE_COLOURS['forest'])
            surf = pygame.Surface((int(w), int(h)), pygame.SRCALPHA)
            rad = max(4, min(30, int(min(w, h) // 3)))
            pygame.draw.rect(surf, edge, surf.get_rect(), border_radius=rad)
            pygame.draw.rect(surf, body, surf.get_rect().inflate(-6, -6), border_radius=max(2, rad-3))
            rng = random.Random(int(w)*7919 + int(h))
            for _ in range(int(w*h // 9000) + 1):
                cx, cy = rng.randrange(12, max(13, int(w)-12)), rng.randrange(14, max(15, int(h)-12))
                r = rng.randrange(6, 15)
                if rng.random() < .5: pygame.draw.circle(surf, hole, (cx, cy), r)
                else: pygame.draw.circle(surf, hole, (cx, cy), r, 3)
            # Grassy rim on the upper edge, like the cut-out ground.
            pygame.draw.rect(surf, top, (3, 0, int(w)-6, 9), border_radius=4)
            for xx in range(6, int(w)-6, 9):
                pygame.draw.circle(surf, top, (xx, 9), 4)
            self._scaled_cache[key] = surf
        return surf

    def draw_cave(self, p):
        x, y, w, h = p[:4]
        sx, sy = int(x-self.camera.x), int(y-self.camera.y)
        if not pygame.Rect(sx, sy, w, h).colliderect(self.screen.get_rect()):
            return
        self.screen.blit(self.cave_surface(w, h), (sx, sy))
        if self.data['theme'] == 'dusk' and self.purple_strip is not None:
            self.tile_row(self.purple_strip, sx-4, sy-12, w+8, 30)

    def _draw_platform_art(self, p, sx, sy, w, h, rect):
        if self.data['theme'] == 'dusk' and self.purple_top is not None:
            self.draw_purple_platform(sx, sy, w, h)
            return
        if self.data['theme'] == 'cave':
            self.screen.blit(self.cave_surface(w, h), (sx, sy))
            return
        if self.data['theme'] == 'ice':
            self.draw_ice_platform(sx, sy, w, h)
            return

        # Large forest floors use the supplied layered soil artwork. The grass
        # surface is placed exactly on the collision Y line; the lower rock layer
        # continues underneath it without changing the physics rectangle.
        if self.data['theme'] != 'factory' and h > 60 and self.assets.get('ground_top'):
            top_h = min(132, max(78, h // 3))
            top = self.scaled(self.assets['ground_top'], (max(1, w), top_h))
            self.screen.blit(top, (sx, sy))
            lower_h = max(1, h - top_h + 3)
            if self.assets.get('ground_bottom'):
                lower = self.scaled(self.assets['ground_bottom'], (max(1, w), lower_h))
                self.screen.blit(lower, (sx, sy + top_h - 3))
            else:
                pygame.draw.rect(self.screen, (65, 43, 29), (sx, sy+top_h, w, lower_h))
            return

        if self.data['theme'] == 'factory':
            pygame.draw.rect(self.screen, (63, 67, 72), rect, border_radius=3)
            pygame.draw.rect(self.screen, (154, 87, 53), (sx, sy, w, min(8, h)), border_radius=3)
            for xx in range(sx+12, sx+w-8, 48):
                pygame.draw.circle(self.screen, (194, 127, 77), (xx, sy+18), 3)
                pygame.draw.line(self.screen, (42, 45, 51), (xx, sy+27), (xx+18, sy+27), 2)
            return

        # Short rectangles are floating platforms only.
        art = self.assets.get('ground') or self.assets.get('platform')
        if art:
            tile_w = min(190, max(90, w))
            tile_h = max(26, int(tile_w * art.get_height() / max(1, art.get_width())))
            tile = self.scaled(art, (tile_w, tile_h))
            for xx in range(sx, sx+w, tile_w):
                self.screen.blit(tile, (xx, sy))
        else:
            pygame.draw.rect(self.screen, (109, 176, 69), (sx, sy, w, min(9, h)), border_radius=3)

    # ---- theme zones: one stage can pass through several environments.
    # 'zones': [[x_start, theme, ice], ...]; everything right of x_start uses that theme.
    def zone_at(self, x):
        zone = None
        for z in self.data.get('zones', []):
            if x >= z[0]: zone = z
        return zone

    def set_theme_at(self, x):
        zone = self.zone_at(x)
        if zone: self.data['theme'] = zone[1]

    def draw_background_zoned(self):
        zones = self.data.get('zones', [])
        cx = self.camera.x + self.camera.width / 2
        self.set_theme_at(cx); self.draw_background()
        BLEND = 500
        for z in zones[1:]:
            d = cx - z[0]
            if -BLEND < d < BLEND:
                # Cross-fade the two skies while the camera passes the border.
                self.set_theme_at(z[0] - 1); self.draw_background(); before = self.screen.copy()
                self.set_theme_at(z[0]); self.draw_background()
                before.set_alpha(int(255 * (BLEND - d) / (2 * BLEND)))
                self.screen.blit(before, (0, 0))
        self.set_theme_at(cx)

    def draw_world(self):
        zoned = bool(self.data.get('zones'))
        block = self.data.get('factory_block')
        for p in self.platforms:
            if block and list(p[:4]) == list(block): continue   # hidden inside the machine art
            if zoned: self.set_theme_at(p[0])
            if not (len(p) > 4 and p[4] == 'rock'): self.draw_platform(p)
        # Pillars are drawn before the rock masses so they slide up into the ceilings.
        self.draw_levers_and_gates()
        for p in self.platforms:
            if zoned: self.set_theme_at(p[0])
            if len(p) > 4 and p[4] == 'rock': self.draw_cave(p)
        self.draw_rocks()
        # Terrain artwork keeps its source aspect ratio; each collision profile
        # is tuned to the visible grass surface of the corresponding cut-out.
        for item in self.data.get('terrain', []):
            kind, x, y, width = item[:4]
            if zoned: self.set_theme_at(x)
            if kind == 'ramp':
                self.draw_ramp(item)
                continue
            art = self.assets.get(kind)
            if art:
                draw_x = x
                if kind in ('slope_down', 'speed_down'):
                    # Item x..x+width is the rim-to-rim span; the outer lip
                    # shoulders extend past it and the rim tops sit on the ground.
                    body, rim_l, rim_r = self.bowl_body(art)
                    scale = width / max(1, rim_r - rim_l)
                    sprite = self.scaled(body, (max(1, round(body.get_width() * scale)),
                                                max(1, round(body.get_height() * scale))))
                    draw_x = x - rim_l * scale
                    draw_y = y - 1
                else:
                    draw_h = max(1, int(width * art.get_height() / max(1, art.get_width())))
                    sprite = self.scaled(art, (int(width), draw_h))
                    if kind == 'slope_up':
                        # Embed the ramp toe into the ground; its visible grass starts at Y.
                        draw_y = int(y - draw_h * 0.74) - 3
                    else:
                        # The hump's flat base rests on the ground line (2 px embedded).
                        draw_y = int(y - draw_h + 2)
                self.screen.blit(sprite, (int(draw_x-self.camera.x), int(draw_y-self.camera.y)))
        # Ground-anchored plants and shrubs. Their visual bottoms overlap the
        # physical ground line by 6 px, while collision geometry remains untouched.
        for i, (decor_x, decor_y) in enumerate(self.data.get('decor', [])):
            sx = int(decor_x-self.camera.x)
            sy = int(decor_y-self.camera.y)
            if zoned: self.set_theme_at(decor_x)
            if self.props:
                self.draw_prop(sx, sy+6, i)
            elif self.data.get('theme') != 'factory':
                self.draw_forest_prop(sx, sy+6, i)
            else:
                self.draw_factory_prop(sx, sy+4, i)

        if zoned: self.set_theme_at(self.camera.x + self.camera.width / 2)
        # Trampoline pads: supplied normal and compressed frames.
        for i,(x,y) in enumerate(self.data['trampolines']):
            pressed=self.tramp_active.get(i,0)>0
            spr=self.assets['pressed'] if pressed and self.assets['pressed'] else self.assets['trampoline']
            if spr:
                size=(104,76) if pressed else (104,94)
                spr=self.scaled(spr,size); base_y=y+25  # align the pad base with the ground platform
                self.screen.blit(spr,(int(x-self.camera.x-52),int(base_y-self.camera.y-size[1])))
            else: pygame.draw.arc(self.screen,(70,190,75),(int(x-self.camera.x-30),int(y-self.camera.y-25),60,30),0,math.pi,5)
        # Hazards.
        # The hazard rectangle defines the art: its bottom is the ground line
        # (the metal base plate rests there) and its top is the spike-tip line.
        # The cut-out is tiled at its own aspect ratio instead of stretched.
        knife=None if self.spike_art else self.assets.get('knife')
        for hz in self.data['hazards']:
            x,y,w,h=hz[:4]; down=len(hz)>4 and hz[4]=='down'
            sx=int(x-self.camera.x); sy=int(y-self.camera.y)
            if self.spike_art:
                self.draw_spike_row(sx, sy, w, h, down)
            elif knife and down:
                tile, tiles, top_off = self.spike_tile(knife, w, h)
                key=('flip',id(tile))
                if key not in self._scaled_cache: self._scaled_cache[key]=pygame.transform.flip(tile,False,True)
                flipped=self._scaled_cache[key]
                for i in range(tiles):
                    self.screen.blit(flipped,(sx+round(i*w/tiles),sy-(tile.get_height()-top_off)))
            elif knife:
                tile, tiles, top_off = self.spike_tile(knife, w, h)
                for i in range(tiles):
                    self.screen.blit(tile,(sx+round(i*w/tiles),sy+h-top_off))
            else:
                for xx in range(sx,sx+w-12,24):
                    pygame.draw.polygon(self.screen,(220,226,198),[(xx,sy+h),(xx+12,sy),(xx+24,sy+h)])
                pygame.draw.line(self.screen,(120,124,128),(sx,sy+h),(sx+w,sy+h),3)
        # Moving industrial presses / saws.
        if True:
            for i,x in enumerate(self.data.get('saws',[])):
                x,base=(x if isinstance(x,list) else (x,350))
                cy=base+int(42*math.sin(self.elapsed*1.6+i*1.7)); sx=int(x-self.camera.x); sy=cy-int(self.camera.y)
                pygame.draw.line(self.screen,(126,130,135),(sx,sy-70),(sx,sy-18),8)
                pygame.draw.circle(self.screen,(225,78,44),(sx,sy),24)
                pygame.draw.circle(self.screen,(45,43,47),(sx,sy),10)
                for a in range(8):
                    ang=a*math.tau/8+self.elapsed*2; pygame.draw.line(self.screen,(255,173,94),(sx+int(13*math.cos(ang)),sy+int(13*math.sin(ang))),(sx+int(22*math.cos(ang)),sy+int(22*math.sin(ang))),3)
        # Industrial direction signs are visual guidance, not collision objects.
        if True:
            for kind,x,y in self.data.get('signs',[]):
                art=self.assets.get('sign_'+kind)
                sx=int(x-self.camera.x); sy=int(y-self.camera.y)
                if art:
                    width=42; height=max(42,int(width*art.get_height()/max(1,art.get_width())))
                    sprite=self.scaled(art,(width,height))
                    self.screen.blit(sprite,(sx-width//2,sy-height))
                else:
                    pygame.draw.circle(self.screen,(239,204,123),(sx,sy-18),18)
                    pygame.draw.circle(self.screen,(79,74,56),(sx,sy-18),18,2)
                    directions={'right':(11,0),'left':(-11,0),'up':(0,-11),'down':(0,11)}
                    dx,dy=directions.get(kind,(10,0))
                    pygame.draw.line(self.screen,(58,57,45),(sx-dx//2,sy-18-dy//2),(sx+dx,sy-18+dy),4)
                    pygame.draw.circle(self.screen,(58,57,45),(sx+dx,sy-18+dy),3)
        # Checkpoints.
        for x,y in self.data['checkpoints']:
            sx=int(x-self.camera.x); sy=int(y-self.camera.y)
            marker=self.assets.get('checkpoint_sign') or self.assets.get('checkpoint_down')
            if marker:
                marker=self.trimmed(marker, min_alpha=20)
                sign_h=74; sign_w=max(1,round(sign_h*marker.get_width()/max(1,marker.get_height())))
                marker=self.scaled(marker,(sign_w,sign_h))
                # The post is planted 4 px into the ground line.
                self.screen.blit(marker,marker.get_rect(midbottom=(sx,sy+4)))
            else:
                pygame.draw.line(self.screen,(205,213,184),(sx,sy-54),(sx,sy),4)
                pygame.draw.polygon(self.screen,(255,194,66),[(sx+2,sy-52),(sx+35,sy-42),(sx+2,sy-30)])
        # Optional legacy key/door support retained for levels that configure it.
        for key in self.keys:
            if not key['taken']:
                kx=int(key['x']-self.camera.x); ky=int(key['y']-self.camera.y)
                pygame.draw.circle(self.screen,(255,221,95),(kx,ky),9,4); pygame.draw.line(self.screen,(255,221,95),(kx+7,ky),(kx+20,ky),4)
        for dx,dy in self.data.get('doors',[]):
            sx=int(dx-self.camera.x); sy=int(dy-self.camera.y)
            if not self.has_key:
                pygame.draw.rect(self.screen,(55,42,47),(sx-14,sy-45,28,45),border_radius=5)
                pygame.draw.rect(self.screen,(219,170,83),(sx-14,sy-45,28,45),2,border_radius=5)
            else:
                pygame.draw.arc(self.screen,(120,225,143),(sx-15,sy-48,30,50),0,math.pi,3)
        # Orbs: the provided egg_point art, not vector substitutes.
        for orb in self.orbs:
            if not orb.collected:
                bob=math.sin(self.elapsed*3+orb.x*.02)*4
                ox=int(orb.x-self.camera.x); oy=int(orb.y-self.camera.y+bob)
                if self.assets.get('orb'):
                    spr=self.scaled(self.assets['orb'],(42,54))
                    self.screen.blit(spr,spr.get_rect(center=(ox,oy)))
                else:
                    pygame.draw.ellipse(self.screen,(255,247,204),(ox-10,oy-15,20,30))
                    pygame.draw.ellipse(self.screen,(255,255,245),(ox-7,oy-12,8,17))
                    pygame.draw.ellipse(self.screen,(222,174,81),(ox-10,oy-15,20,30),2)
                    pygame.draw.circle(self.screen,(255,255,255),(ox+12,oy-12),3)
        # Exit house art: every chapter ends at the house.
        ex,ey=self.data['exit']; sx=int(ex-self.camera.x); sy=int(ey-self.camera.y)
        if True:
            house_ground = int(self.ground_line_at(ex) - self.camera.y + 8)
            if self.data.get('exit_kind')=='stone' and self.assets.get('stone_sphere'):
                self.draw_stone_shrine(sx, house_ground-8)
            elif self.assets.get('exit'):
                exit_art=self.assets['exit']
                house_h=190
                house_w=max(1,int(house_h*exit_art.get_width()/max(1,exit_art.get_height())))
                house=self.scaled(exit_art,(house_w,house_h))
                self.screen.blit(house,house.get_rect(midbottom=(sx,house_ground)))
            else:
                self.draw_end_house(sx,house_ground)
        elif self.stage!=3:
            gate_open=(self.collected>=self.data['required'] and (not self.keys or self.has_key))
            gate_col=(76,174,103) if gate_open else (22,45,48)
            glow=(142,255,170) if gate_open else (255,205,95)
            pygame.draw.rect(self.screen,gate_col,(sx-24,sy-70,48,70),border_radius=10)
            pygame.draw.rect(self.screen,glow,(sx-24,sy-70,48,70),3,border_radius=10)
            pygame.draw.circle(self.screen,glow,(sx,sy-36),11)
        # particles
        for x,y,vx,vy,t,c in self.particles:
            pygame.draw.circle(self.screen,c,(int(x-self.camera.x),int(y-self.camera.y)),max(1,int(5*t/.6)))

    # Chapter 3 colour machine: the intact and damaged cut-outs share one
    # 928x1152 canvas. MACHINE_SCALE makes the grey body (rows 590..955) about
    # 100 px tall, so its top is reachable with a normal jump and matches the
    # solid block listed in stage_03.json (factory_block).
    MACHINE_SCALE = 0.274
    MACHINE_BODY_CENTER_COL = 510
    MACHINE_ANCHOR_ROW = {'factory': 955, 'factory_damaged': 867}

    def draw_scene(self):
        """World, colour-drain layer, machine and ball, in that order."""
        self.draw_background_zoned(); self.draw_world()
        drain = getattr(self, 'color_drain', 0.0)
        if drain > 0.01:
            gray = pygame.transform.grayscale(self.screen)
            gray.fill((236, 196, 238), special_flags=pygame.BLEND_MULT)
            gray.set_alpha(int(235 * min(1.0, drain)))
            self.screen.blit(gray, (0, 0))
        self.draw_machine()
        self.draw_wind()
        self.player.draw(self.screen, self.camera)
        self.draw_water()
        self.draw_lava()

    def machine_block(self):
        block = self.data.get('factory_block')
        return pygame.Rect(block) if block else None

    def draw_machine(self):
        if 'factory_target' not in self.data:
            return
        fx, _ = self.data['factory_target']
        block = self.machine_block()
        ground = block.bottom if block else 550
        key = 'factory_damaged' if self.factory_damaged else 'factory'
        art = self.assets.get(key) or self.assets.get('factory')
        if not art:
            self.draw_factory_machine(int(fx-self.camera.x), int(ground-self.camera.y), self.factory_damaged)
            return
        s = self.MACHINE_SCALE
        sprite = self.scaled(art, (max(1, round(art.get_width()*s)), max(1, round(art.get_height()*s))))
        anchor = self.MACHINE_ANCHOR_ROW.get(key, art.get_height())
        x = fx - self.MACHINE_BODY_CENTER_COL*s - self.camera.x
        y = ground - anchor*s + 2 - self.camera.y
        self.screen.blit(sprite, (int(x), int(y)))

    def draw_forest_prop(self, x, ground_y, index):
        # Clean, repeatable placement: alternate shrub and two plant silhouettes.
        if index % 3 == 0:
            pygame.draw.ellipse(self.screen, (34, 71, 35), (x-42, ground_y-27, 84, 30))
            for ox, oy, rw, rh, col in [
                (-28,-36,42,44,(48,112,48)),(-4,-49,48,58,(63,139,54)),
                (23,-34,39,42,(39,101,45)),(-14,-54,26,34,(92,165,67))]:
                pygame.draw.ellipse(self.screen,col,(x+ox-rw//2,ground_y+oy-rh//2,rw,rh))
            pygame.draw.ellipse(self.screen,(112,176,72),(x-18,ground_y-64,22,12))
        else:
            stem_h = 58 if index % 3 == 1 else 72
            stem_col = (45,105,49) if index % 3 == 1 else (63,115,42)
            pygame.draw.line(self.screen,stem_col,(x,ground_y-2),(x-3,ground_y-stem_h),5)
            for j in range(4):
                yy=ground_y-stem_h+12+j*12
                side=-1 if j%2==0 else 1
                leaf=pygame.Rect(x-2 if side<0 else x-2,yy,26,12)
                pygame.draw.ellipse(self.screen,(74+index%2*10,145,63),leaf.move(side*9,0))
                pygame.draw.ellipse(self.screen,(145,190,82),leaf.move(side*9+4,2).inflate(-10,-5))
            pygame.draw.ellipse(self.screen,(180,205,104),(x-8,ground_y-stem_h-8,15,15))

    def draw_factory_machine(self, x, ground_y, damaged=False):
        body = (83, 88, 91) if not damaged else (112, 69, 48)
        pygame.draw.ellipse(self.screen,(25,27,31),(x-145,ground_y-12,290,24))
        pygame.draw.rect(self.screen,body,(x-112,ground_y-138,224,138),border_radius=9)
        pygame.draw.polygon(self.screen,(123,127,128),[(x-130,ground_y-138),(x,ground_y-184),(x+130,ground_y-138)])
        pygame.draw.rect(self.screen,(43,48,52),(x-85,ground_y-112,170,22),border_radius=5)
        for xx in (x-62,x,x+62):
            pygame.draw.circle(self.screen,(221,117,54) if damaged else (92,190,172),(xx,ground_y-77),17)
            pygame.draw.circle(self.screen,(35,40,43),(xx,ground_y-77),7)
        pygame.draw.rect(self.screen,(45,49,54),(x-34,ground_y-46,68,46),border_radius=5)
        for xx in range(x-96,x+100,32):
            pygame.draw.line(self.screen,(180,139,90),(xx,ground_y-20),(xx+12,ground_y-20),3)

    def draw_factory_prop(self, x, ground_y, index):
        pygame.draw.rect(self.screen,(70,75,73),(x-17,ground_y-46,34,48),border_radius=5)
        pygame.draw.rect(self.screen,(177,103,59),(x-21,ground_y-50,42,9),border_radius=3)
        pygame.draw.circle(self.screen,(230,126,57),(x,ground_y-28),7)
        pygame.draw.line(self.screen,(45,47,50),(x-12,ground_y-8),(x+12,ground_y-8),3)

    def ground_line_at(self, world_x):
        floors = [p for p in self.platforms if p[3] > 60 and len(p) < 5]
        candidates = [p for p in floors if p[0] <= world_x <= p[0]+p[2]]
        if not candidates:
            candidates = floors
        if not candidates:
            return float(self.data['exit'][1])
        platform = min(candidates, key=lambda p: abs((p[0]+p[2]/2)-world_x))
        line = float(platform[1])
        for item in self.data.get('terrain', []):
            if item[1] <= world_x <= item[1]+item[3]:
                from entities.player import Player
                line = Player.terrain_surface(item, world_x)
                break
        return line

    def draw_end_house(self, x, ground_y):
        # Larger final cottage, with the lower wall embedded 8 px into the soil.
        pygame.draw.ellipse(self.screen,(30,48,31),(x-91,ground_y-15,182,24))
        pygame.draw.rect(self.screen,(171,111,66),(x-76,ground_y-120,152,120),border_radius=7)
        pygame.draw.polygon(self.screen,(111,54,38),[(x-92,ground_y-112),(x,ground_y-190),(x+92,ground_y-112)])
        pygame.draw.polygon(self.screen,(173,83,50),[(x-78,ground_y-115),(x,ground_y-177),(x+78,ground_y-115)])
        pygame.draw.rect(self.screen,(87,53,38),(x-17,ground_y-67,34,67),border_radius=5)
        pygame.draw.circle(self.screen,(239,195,102),(x+8,ground_y-34),3)
        for wx in (x-55,x+36):
            pygame.draw.rect(self.screen,(67,115,126),(wx,ground_y-91,23,27),border_radius=3)
            pygame.draw.rect(self.screen,(230,202,143),(wx,ground_y-91,23,27),2)
            pygame.draw.line(self.screen,(230,202,143),(wx+11,ground_y-91),(wx+11,ground_y-64),2)
            pygame.draw.line(self.screen,(230,202,143),(wx,ground_y-78),(wx+23,ground_y-78),2)

    def draw_hud(self):
        """Draw the score/reward HUD inside the new decorative Game_Frame."""
        w, h = self.screen.get_size()
        frame = self.assets.get('game_frame')

        frame_w = min(470, int(w * 0.62))
        if frame is not None:
            ratio = frame.get_height() / max(1, frame.get_width())
            frame_h = max(1, int(frame_w * ratio))
            frame_img = self.scaled(frame, (frame_w, frame_h))
            frame_x = (w - frame_w) // 2
            frame_y = 5
            self.screen.blit(frame_img, (frame_x, frame_y))
        else:
            frame_h = 118
            frame_x = (w - frame_w) // 2
            frame_y = 5
            panel(self.screen, (frame_x, frame_y, frame_w, frame_h), 225)

        # Stage name is centered along the upper part of the frame.
        title = self.font.render(str(self.data.get('name', f'STAGE {self.stage}')), True, (255, 239, 190))
        title_rect = title.get_rect(
            center=(w // 2, frame_y + int(frame_h * 0.23))
        )
        self.screen.blit(title, title_rect)

        # The game has 30 egg collectibles in the first two stages; keep the
        # requested 0/30 presentation consistent across the HUD.
        total = len(getattr(self, 'orbs', [])) or 30
        count = min(total, int(getattr(self, 'collected', 0)))
        icon = self.assets.get('egg_ui') or self.assets.get('orb')
        icon_size = max(20, int(frame_h * 0.22))
        icon_img = self.scaled(icon, (icon_size, icon_size)) if icon is not None else None

        row_y = frame_y + int(frame_h * 0.52)
        score = self.font.render(f'{count}/{total}', True, (255, 246, 220))
        score_x = w // 2 - 150
        self.screen.blit(score, (score_x, row_y - score.get_height() // 2))
        if icon_img is not None:
            self.screen.blit(icon_img, (score_x + score.get_width() + 7, row_y - icon_size // 2))

        losses = self.small.render(f'LOSSES: {getattr(self, "deaths", 0)}', True, (255, 239, 205))
        self.screen.blit(losses, losses.get_rect(center=(w // 2, row_y)))

        # Play time, shown at the top right like a stopwatch.
        t = int(getattr(self, 'elapsed', 0))
        clock = self.font.render(f'{t//60}:{t%60:02d}', True, (255, 246, 220))
        box = clock.get_rect(topright=(w - 16, 14)).inflate(24, 12)
        panel(self.screen, box, 200)
        self.screen.blit(clock, clock.get_rect(center=box.center))

        reward_label = self.small.render('REWARD', True, (255, 239, 205))
        reward_x = w // 2 + 82
        self.screen.blit(reward_label, (reward_x, row_y - reward_label.get_height() // 2))
        if icon_img is not None:
            self.screen.blit(icon_img, (reward_x + reward_label.get_width() + 6, row_y - icon_size // 2))

    def update_game(self,dt,keys):
        self.elapsed+=dt
        for i in self.tramp_active: self.tramp_active[i]=max(0,self.tramp_active[i]-dt)
        self.update_gates(dt)
        self.update_stone_toggle(keys)
        zone = self.zone_at(self.player.body.x)
        if zone: self.data['ice'] = bool(zone[2])
        self.apply_environment(dt,keys)
        self.smash_rocks()
        landed,jumped=self.player.update(dt,keys,self.data,self.platforms+self.gate_solids()+self.rock_solids()); b=self.player.body
        if self.player.hurt_timer>0:
            self.camera.update(b,self.world_w,self.world_h,dt)
            return
        if jumped: self.audio.event('jump')
        if landed: self.audio.event('land')
        # Orb collection is unique per instance and stage-local.
        for orb in self.orbs:
            if not orb.collected and math.hypot(orb.x-b.x,orb.y-b.y)<31:
                orb.collected=True; self.collected+=1; self.best_collected[self.stage]=max(self.best_collected.get(self.stage,0),self.collected); self.audio.event('collect'); self.burst(orb.x,orb.y,(255,237,183))
                half=max(1,math.ceil(len(self.orbs)*0.5))
                if self.stage<self.LAST_STAGE and self.collected>=half and self.unlocked<self.stage+1:
                    self.unlocked=self.stage+1
                self.save_progress()
        # Optional legacy keys are independent, one-time collectibles.
        for key in self.keys:
            if not key['taken'] and math.hypot(key['x']-b.x,key['y']-b.y)<30:
                key['taken']=True; self.has_key=True; self.audio.event('collect'); self.burst(key['x'],key['y'],(255,221,95))
        # Trampoline contact, with compression animation and strong launch velocity.
        for i,(x,y) in enumerate(self.data['trampolines']):
            if abs(b.x-x)<43 and abs((b.y+b.radius)-y)<32 and b.vy>=0:
                b.y=y-b.radius-2; b.vy=-1120; b.on_ground=False; self.tramp_active[i]=.22
                self.audio.event('trampoline'); self.burst(x,y,(116,235,107))
        # Levers: touching one flips it down and raises its linked pillar.
        for lever in self.levers:
            if not lever['pulled'] and self.hit_rect(b.x,b.y,b.radius,self.lever_rect(lever)):
                lever['pulled']=True
                if 0<=lever['gate']<len(self.gates): self.gates[lever['gate']]['opening']=True
                self.audio.event('checkpoint'); self.burst(lever['x'],lever['y']-24,(255,150,60))
                self.notice='Click! A red pillar is opening somewhere ahead.'; self.notice_timer=2.2
        for gate in self.gates:
            if gate['open']<0.05:
                x,y,w,h=gate['rect']
                if abs(b.x-x if b.x<x else b.x-(x+w))<b.radius+6 and y<b.y<y+h:
                    self.notice='This red pillar is locked. Hit the lever to open it!'; self.notice_timer=1.6
        # Checkpoints become active only once crossed.
        for x,y in self.data['checkpoints']:
            if abs(b.x-x)<26 and abs(b.y-y)<65 and self.checkpoint[0]!=x:
                self.checkpoint=[x,y-60]; self.saved_checkpoints[str(self.stage)]=list(self.checkpoint); self.audio.event('checkpoint'); self.save_progress()
                self.burst(x,y-60,(255,214,120))
        # Hazards and out-of-world fall.
        danger=b.y>self.world_h+100 or (self.player.invulnerable<=0 and any(self.hit_rect(b.x,b.y,b.radius,h[:4]) for h in self.data['hazards']))
        if any(self.hit_rect(b.x,b.y,b.radius-3,(l.x,l.y+8,l.w,l.h)) for l in self.lavas): danger=True
        for i,x in enumerate(self.data.get('saws',[])):
            if True:
                x,base=(x if isinstance(x,list) else (x,350))
                cy=base+42*math.sin(self.elapsed*1.6+i*1.7)
                if math.hypot(b.x-x,b.y-cy)<42: danger=True
        if danger and self.player.invulnerable<=0:
            self.respawn()
            self.camera.update(self.player.body,self.world_w,self.world_h,dt)
            return
        # Factory roof collision is the final objective: the player must fall onto it
        # from above after a real jump. The damaged art is shown exactly once.
        if 'factory_target' in self.data and not self.factory_damaged:
            fx,fy=self.data.get('factory_target',[5900,420])
            block=self.machine_block()
            half=(block.width/2+8) if block else 125
            if abs(b.x-fx)<half and b.vy>=0 and b.y+b.radius>=fy-8 and b.y-b.radius<fy+22:
                b.y=fy-b.radius; b.vy=-420; self.factory_damaged=True
                self.factory_damage_timer=2.2; self.audio.play_file('win.ogg')
                for color in ((255,135,67),(255,226,90),(110,214,92),(86,170,255),(214,104,226)):
                    self.burst(fx,fy,color)
                self.notice='The machine is broken and the colours are back! Roll on to the '+('stone sphere.' if self.data.get('exit_kind')=='stone' else 'house.')
                self.notice_timer=3.2
        if 'factory_target' in self.data:
            self.update_color_drain(dt, b)

        # Exit gating is enforced even when the player reaches the visible gate early.
        ex,ey=self.data['exit']
        if 'factory_target' in self.data and not self.factory_damaged and math.hypot(ex-b.x,ey-b.y)<65:
            self.notice='Break the colour machine first: jump on top of it!'; self.notice_timer=2.5
        elif math.hypot(ex-b.x,ey-b.y)<65:
            if self.collected < self.data['required']:
                self.notice=f"You need {self.data['required']-self.collected} more white orbs to unlock the exit!"
                self.notice_timer=2.5
            elif self.keys and not self.has_key:
                self.notice='Find the key to unlock the exit!'
                self.notice_timer=2.5
            elif self.stage<self.LAST_STAGE:
                if self.data.get('exit_kind')=='stone':
                    self.stone_skill=True; self.burst(ex,ey-40,(200,200,210)); self.burst(ex,ey-40,(150,150,160))
                self.stages.complete(self.stage); self.unlocked=max(self.unlocked,self.stage+1); self.save_progress()
                self.state='stage_clear'; self.menu_sel=0; self.audio.stop_music(); self.audio.play_file('win.ogg')
            else:
                self.state='victory'; self.menu_sel=0; self.audio.stop_music(); self.audio.play_file('win.ogg')
        if getattr(self,'notice_timer',0)>0: self.notice_timer=max(0,self.notice_timer-dt)
        self.camera.update(b,self.world_w,self.world_h,dt)
        for p in self.particles: p[0]+=p[2]*dt; p[1]+=p[3]*dt; p[4]-=dt
        self.particles=[p for p in self.particles if p[4]>0]

    # Lever art: both frames share the orange box; these are its centre column
    # and bottom row in the 1536x1024 source canvases, so the box stays planted
    # in place when the handle flips from up to down.
    LEVER_BOX = {'lever_up': (905, 715, 450), 'lever_down': (995, 755, 630)}
    LEVER_BOX_W = 50          # on-screen width of the orange box
    GATE_OPEN_TIME = 0.7      # seconds for a pillar to slide fully up

    def lever_rect(self, lever):
        w = self.LEVER_BOX_W + 34
        return pygame.Rect(int(lever['x'] - w/2), int(lever['y'] - 52), w, 52)

    def gate_rect(self, gate):
        x, y, w, h = gate['rect']
        return [x, y - h*gate['open'], w, h]

    def gate_solids(self):
        return [self.gate_rect(g) for g in self.gates if g['open'] < 0.98]

    def update_gates(self, dt):
        for gate in self.gates:
            if gate['opening'] and gate['open'] < 1.0:
                gate['open'] = min(1.0, gate['open'] + dt/self.GATE_OPEN_TIME)

    def draw_levers_and_gates(self):
        pillar = self.assets.get('pillar')
        for gate in self.gates:
            x, y, w, h = self.gate_rect(gate)
            sx, sy = int(x - self.camera.x), int(y - self.camera.y)
            if sx > self.screen.get_width() or sx + w < 0: continue
            if pillar:
                spr = self.scaled(self.trimmed(pillar, 128), (int(w), int(h)))
                self.screen.blit(spr, (sx, sy))
            else:
                pygame.draw.rect(self.screen, (214, 52, 20), (sx, sy, int(w), int(h)), border_radius=6)
                pygame.draw.rect(self.screen, (60, 12, 6), (sx, sy, int(w), int(h)), 3, border_radius=6)
        for lever in self.levers:
            key = 'lever_down' if lever['pulled'] else 'lever_up'
            art = self.assets.get(key)
            sx, sy = int(lever['x'] - self.camera.x), int(lever['y'] - self.camera.y)
            if art:
                cx, bottom, box_w = self.LEVER_BOX[key]
                s = self.LEVER_BOX_W / box_w
                spr = self.scaled(art, (max(1, round(art.get_width()*s)), max(1, round(art.get_height()*s))))
                self.screen.blit(spr, (int(sx - cx*s), int(sy + 3 - bottom*s)))
            else:
                pygame.draw.rect(self.screen, (240, 130, 30), (sx-22, sy-40, 44, 40))
                ang = math.radians(210 if lever['pulled'] else 150)
                ex, ey = sx + int(34*math.cos(ang)), sy - 22 - int(34*math.sin(ang))
                pygame.draw.line(self.screen, (150, 150, 160), (sx, sy-22), (ex, ey), 6)
                pygame.draw.circle(self.screen, (225, 30, 20), (ex, ey), 10)

    # ---------------------------------------------------------------- water, wind, stone
    LAST_STAGE = 3            # chapter 3 ends the game
    STONE_STAGE = 3           # the stone skill is usable from this chapter on
    STONE_KEYS = (pygame.K_e, pygame.K_LSHIFT, pygame.K_RSHIFT)
    WIND_LIFT = 3300.0        # upward acceleration at the bottom of a wind column
    WIND_FADE = 90.0          # px under the column top where the lift fades out
    WIND_MAX_RISE = 430.0

    def update_stone_toggle(self, keys):
        pressed = any(keys[k] for k in self.STONE_KEYS)
        if pressed and not self._stone_key_down and self.player.hurt_timer <= 0:
            if self.stone_skill and self.stage >= self.STONE_STAGE:
                self.player.stone = not self.player.stone
                b = self.player.body
                self.burst(b.x, b.y, (170, 170, 180) if self.player.stone else (235, 80, 70))
                self.audio.event('gate')
        self._stone_key_down = pressed

    def water_at(self, x, y):
        for w in self.waters:
            if w.left <= x <= w.right and w.top - 25 <= y <= w.bottom:
                return w
        return None

    def apply_environment(self, dt, keys):
        """Buoyancy/drag in water and lift in wind columns, applied before the player moves."""
        if self.player.hurt_timer > 0:
            return
        b = self.player.body; stone = self.player.stone
        self.swim_cooldown = max(0.0, self.swim_cooldown - dt)
        water = self.water_at(b.x, b.y)
        if water:
            depth = b.y - water.top                                    # centre depth
            sub = max(0.0, min(1.0, (depth + b.radius) / (2*b.radius)))  # submerged fraction
            if sub > 0:
                if stone:
                    # A stone sinks, but water slows it to a steady glide.
                    b.vy = min(b.vy, 230.0)
                else:
                    # Buoyancy beats gravity, so the ball bobs at the surface.
                    b.vy -= 1850.0 * 1.95 * sub * dt
                    b.vy = max(b.vy, -380.0)
                drag = max(0.0, 1.0 - 3.2*sub*dt)
                b.vy *= drag; b.vx *= max(0.0, 1.0 - 1.4*sub*dt)
                jump = keys[pygame.K_SPACE] or keys[pygame.K_UP] or keys[pygame.K_w]
                if jump and not stone and depth < b.radius + 10 and self.swim_cooldown <= 0:
                    b.vy = -640.0; self.swim_cooldown = 0.35   # leap out of the water
                if not getattr(self, '_splashed', False) and abs(depth) < 8:
                    self.burst(b.x, water.top, (170, 215, 255)); self._splashed = True
        else:
            self._splashed = False
        if not stone:
            for w in self.winds:
                if w.left - 4 <= b.x <= w.right + 4 and w.top - 40 <= b.y <= w.bottom:
                    fade = max(0.0, min(1.0, (b.y - w.top) / self.WIND_FADE))
                    b.vy -= self.WIND_LIFT * fade * dt
                    b.vy *= max(0.0, 1.0 - 2.8*dt)          # air drag: settle into a hover
                    b.vy = max(b.vy, -self.WIND_MAX_RISE)
                    break

    def rock_solids(self):
        return [list(r['rect']) for r in self.rocks if not r['broken']]

    def smash_rocks(self):
        b = self.player.body
        for rock in self.rocks:
            if rock['broken']:
                continue
            if self.hit_rect(b.x, b.y, b.radius + 4, rock['rect']):
                if self.player.stone:
                    rock['broken'] = True
                    r = rock['rect']
                    for _ in range(3):
                        self.burst(r.centerx, r.centery, (128, 124, 120))
                        self.burst(r.centerx, r.bottom - 20, (90, 86, 84))
                    self.audio.event('land')
                    self.notice = 'CRASH! The stone ball smashed the rock pile.'; self.notice_timer = 1.8
                elif self.stage >= self.STONE_STAGE:
                    self.notice = 'Too hard for a rubber ball! Press E to turn into stone.'; self.notice_timer = 1.8

    def draw_rocks(self):
        pile, rubble = self.assets.get('rock_pile'), self.assets.get('rock_rubble')
        for rock in self.rocks:
            r = rock['rect']; sx, sy = r.x - int(self.camera.x), r.y - int(self.camera.y)
            if sx > self.screen.get_width() + 200 or sx + r.w < -200:
                continue
            if not rock['broken']:
                if pile:
                    spr = self.scaled(self.trimmed(pile), (r.w + 16, r.h + 8))
                    self.screen.blit(spr, (sx - 8, sy - 4))
                else:
                    pygame.draw.rect(self.screen, (110, 106, 104), (sx, sy, r.w, r.h), border_radius=18)
            elif rubble:
                art = self.trimmed(rubble)
                w = int(r.w * 1.7); h = max(1, int(w * art.get_height() / art.get_width()))
                spr = self.scaled(art, (w, h))
                self.screen.blit(spr, spr.get_rect(midbottom=(sx + r.w // 2, sy + r.h + 4)))

    def draw_wind(self):
        if not self.winds:
            return
        layer = pygame.Surface(self.screen.get_size(), pygame.SRCALPHA)
        for w in self.winds:
            sx, sy = w.x - int(self.camera.x), w.y - int(self.camera.y)
            if sx > layer.get_width() or sx + w.w < 0:
                continue
            pygame.draw.rect(layer, (255, 255, 255, 26), (sx, sy, w.w, w.h), border_radius=14)
            # Rising glints, like the sparkles of an updraft.
            for i in range(max(4, w.w // 9)):
                seed = i * 97.31
                px = sx + (seed * 7.3) % max(1, w.w)
                py = sy + w.h - ((self.elapsed * (120 + (i % 5) * 30) + seed * 13) % w.h)
                fade = min(1.0, (py - sy) / 60.0)
                rad = 3 + i % 3
                pygame.draw.circle(layer, (255, 255, 255, int(170 * fade)), (int(px), int(py)), rad)
                pygame.draw.circle(layer, (255, 255, 255, int(55 * fade)), (int(px), int(py)), rad * 3)
        self.screen.blit(layer, (0, 0))

    def draw_water(self):
        if not self.waters:
            return
        layer = pygame.Surface(self.screen.get_size(), pygame.SRCALPHA)
        for w in self.waters:
            sx, sy = w.x - int(self.camera.x), w.y - int(self.camera.y)
            if sx > layer.get_width() or sx + w.w < 0:
                continue
            pts = [(sx, sy + w.h)]
            for xx in range(0, w.w + 1, 8):
                pts.append((sx + xx, sy + 4 * math.sin(self.elapsed * 2.4 + (w.x + xx) * 0.045)))
            pts.append((sx + w.w, sy + w.h))
            pygame.draw.polygon(layer, (70, 130, 245, 120), pts)
            pygame.draw.lines(layer, (200, 230, 255, 200), False, pts[1:-1], 3)
            for i in range(max(2, w.w // 60)):
                seed = i * 53.7 + w.x
                bx = sx + (seed * 3.1) % max(1, w.w)
                by = sy + w.h - ((self.elapsed * 45 + seed * 9) % max(1, w.h))
                pygame.draw.circle(layer, (225, 240, 255, 120), (int(bx), int(by)), 4, 1)
        self.screen.blit(layer, (0, 0))

    def draw_stone_shrine(self, sx, ground_y):
        """Chapter 3 goal: the stone sphere that teaches the stone skill."""
        art = self.assets.get('stone_sphere')
        size = 96
        bob = int(math.sin(self.elapsed * 2.2) * 6)
        glow = pygame.Surface((220, 220), pygame.SRCALPHA)
        for rad, a in ((100, 25), (78, 40), (60, 55)):
            pygame.draw.circle(glow, (255, 240, 190, a), (110, 110), rad)
        cy = ground_y - 30 - size // 2 + bob
        self.screen.blit(glow, glow.get_rect(center=(sx, cy)))
        pygame.draw.ellipse(self.screen, (92, 86, 80), (sx - 62, ground_y - 30, 124, 34))
        pygame.draw.ellipse(self.screen, (130, 124, 116), (sx - 56, ground_y - 34, 112, 22))
        spr = self.scaled(self.trimmed(art), (size, size))
        self.screen.blit(spr, spr.get_rect(center=(sx, cy)))

    def draw_skill_hint(self):
        if not (self.stone_skill and self.stage >= self.STONE_STAGE):
            return
        state = 'STONE' if self.player.stone else 'RUBBER'
        label = self.small.render(f'[E] FORM: {state}', True, (255, 239, 205))
        box = label.get_rect(bottomleft=(14, self.screen.get_height() - 12)).inflate(18, 10)
        panel(self.screen, box, 200)
        self.screen.blit(label, label.get_rect(center=box.center))

    @staticmethod
    def hit_rect(x,y,r,rect):
        # True circle-vs-rectangle overlap: no phantom hits at the corners.
        return circle_rect(x,y,r,pygame.Rect(rect))

    # The machine drains colour from the world as the ball approaches it.
    DRAIN_START, DRAIN_FULL = 1300, 350   # world px before the machine centre

    def update_color_drain(self, dt, b):
        fx = self.data.get('factory_target', [0, 0])[0]
        if self.factory_damaged:
            target, speed = 0.0, 0.55      # about two seconds to bring every colour back
        else:
            t = (b.x - (fx - self.DRAIN_START)) / max(1.0, self.DRAIN_START - self.DRAIN_FULL)
            target, speed = max(0.0, min(1.0, t)), 1.6
        if self.color_drain < target: self.color_drain = min(target, self.color_drain + speed*dt)
        else: self.color_drain = max(target, self.color_drain - speed*dt)
        self.audio.set_music_duck(1.0 - 0.7*self.color_drain)

    def burst(self,x,y,color):
        for _ in range(12):
            a=random.random()*math.tau; v=random.uniform(55,175)
            self.particles.append([x,y,math.cos(a)*v,math.sin(a)*v,random.uniform(.25,.6),color])

    def respawn(self):
        if self.player.invulnerable>0: return
        self.deaths+=1; self.player=Player(*self.checkpoint); self.player.dizzy_timer=.85; self.player.hurt_timer=.42; self.player.invulnerable=1.4; self.audio.event('hurt')

    def centered(self,title,subtitle,items,selected=0):
        w,h=self.screen.get_size(); panel(self.screen,(w//2-250,h//2-178,500,356),235)
        t=self.big.render(title,True,(255,218,145)); self.screen.blit(t,t.get_rect(center=(w//2,h//2-108)))
        if title=='VICTORY!' and self.assets.get('happy'):
            happy=self.scaled(self.assets['happy'],(58,58)); self.screen.blit(happy,happy.get_rect(center=(w//2+205,h//2-108)))
        label=self.small.render(subtitle,True,(190,211,206)); self.screen.blit(label,label.get_rect(center=(w//2,h//2-58)))
        self._screen_menu_hitboxes=[]
        for i,item in enumerate(items):
            col=(255,221,145) if i==selected else (225,231,219)
            label=self.font.render(item,True,col); rect=label.get_rect(center=(w//2,h//2-5+i*48))
            # Make the full menu row easy to click, not just the text glyphs.
            hit=pygame.Rect(w//2-190,rect.centery-19,380,38)
            if i==selected: pygame.draw.rect(self.screen,(90,105,75),hit,2,border_radius=9)
            self.screen.blit(label,label.get_rect(center=hit.center))
            self._screen_menu_hitboxes.append((hit,i))
        text(self.screen,self.small,'UP / DOWN SELECT     ENTER CONFIRM',(w//2-155,h//2+145),(165,184,181))

    def draw_pause_menu(self):
        """Render the image-based pause menu while preserving keyboard and mouse controls."""
        w, h = self.screen.get_size()

        # Darken the live game behind the panel without freezing or replacing it.
        shade = pygame.Surface((w, h), pygame.SRCALPHA)
        shade.fill((3, 12, 20, 155))
        self.screen.blit(shade, (0, 0))

        panel_img = self.assets.get('pause_panel')
        if panel_img is not None:
            max_h = int(h * 0.94)
            max_w = int(w * 0.78)
            scale = min(max_h / panel_img.get_height(), max_w / panel_img.get_width())
            panel_size = (max(1, int(panel_img.get_width() * scale)),
                          max(1, int(panel_img.get_height() * scale)))
            panel_scaled = self.scaled(panel_img, panel_size)
            panel_rect = panel_scaled.get_rect(center=(w // 2, h // 2))
            self.screen.blit(panel_scaled, panel_rect)
        else:
            panel_rect = pygame.Rect(0, 0, min(470, int(w * .78)), min(520, int(h * .9)))
            panel_rect.center = (w // 2, h // 2)
            panel(self.screen, panel_rect, 245)
            title = self.big.render('PAUSED', True, (255, 218, 145))
            self.screen.blit(title, title.get_rect(center=(w // 2, panel_rect.top + 75)))

        button_assets = (
            self.assets.get('resume_game_button'),
            self.assets.get('restart_game_button'),
            self.assets.get('main_menu_button'),
        )
        # The generated buttons are wide assets; scale them to fit vertically
        # inside the tall Pause_Panel while retaining their original aspect ratio.
        available_w = max(180, int(panel_rect.width * 0.72))
        gap = max(3, int(panel_rect.height * 0.018))
        button_h = int((panel_rect.height * 0.68 - 2 * gap) / 3)
        button_w = available_w
        for asset in button_assets:
            if asset is not None:
                button_w = min(button_w, int(button_h * asset.get_width() / max(1, asset.get_height())))
        button_h = min(button_h, int(button_w * 0.36))
        button_w = min(available_w, int(button_h * 3.0))
        stack_h = button_h * 3 + gap * 2
        start_y = panel_rect.top + int(panel_rect.height * 0.22)
        if start_y + stack_h > panel_rect.bottom - int(panel_rect.height * 0.035):
            start_y = panel_rect.bottom - int(panel_rect.height * 0.035) - stack_h

        self._screen_menu_hitboxes = []
        for index, asset in enumerate(button_assets):
            if asset is not None:
                aspect = asset.get_width() / max(1, asset.get_height())
                size = (max(1, int(button_h * aspect)), button_h)
                button = self.scaled(asset, size)
                rect = button.get_rect(center=(w // 2, start_y + index * (button_h + gap) + button_h // 2))
                if index == self.menu_sel:
                    # A slight scale-up is a clear focus cue without adding a generic box.
                    focused_h = int(button_h * 1.035)
                    focused_size = (max(1, int(focused_h * aspect)), focused_h)
                    button = self.scaled(asset, focused_size)
                    rect = button.get_rect(center=rect.center)
                self.screen.blit(button, rect)
            else:
                labels = ('RESUME', 'RESTART STAGE', 'MAIN MENU')
                rect = pygame.Rect(0, 0, button_w, button_h)
                rect.center = (w // 2, start_y + index * (button_h + gap) + button_h // 2)
                pygame.draw.rect(self.screen, (14, 48, 67), rect, border_radius=14)
                pygame.draw.rect(self.screen, (255, 207, 90), rect, 3, border_radius=14)
                label = self.font.render(labels[index], True, (255, 239, 190))
                self.screen.blit(label, label.get_rect(center=rect.center))
            hitbox = rect.inflate(8, 8)
            self._screen_menu_hitboxes.append((hitbox, index))

    def draw_notice(self):
        if getattr(self,'notice_timer',0)>0:
            msg=getattr(self,'notice',''); w=self.screen.get_width()
            panel(self.screen,(w//2-255,self.screen.get_height()-90,510,52),225)
            surf=self.small.render(msg,True,(255,222,164)); self.screen.blit(surf,surf.get_rect(center=(w//2,self.screen.get_height()-64)))

    def draw_main_menu(self):
        w,h=self.screen.get_size()
        self.screen.fill((76,43,25))
        # Warm book-coloured background with the original book cover centred.
        for y in range(h):
            t=y/max(1,h-1); col=(int(103-28*t),int(61-17*t),int(35-8*t))
            pygame.draw.line(self.screen,col,(0,y),(w,y))
        book=self.trimmed(self.assets.get('main_page'))
        if book:
            bw=min(int(w*.64),int(h*.90)); bh=int(bw*book.get_height()/book.get_width())
            if bh>int(h*.90): bh=int(h*.90); bw=int(bh*book.get_width()/book.get_height())
            art=self.scaled(book,(bw,bh)); self.screen.blit(art,art.get_rect(center=(w//2,h//2+8)))
        logo=self.trimmed(self.assets.get('logo'))
        if logo:
            lw=min(230,int(w*.28)); lh=max(1,int(lw*logo.get_height()/logo.get_width()))
            self.screen.blit(self.scaled(logo,(lw,lh)),self.scaled(logo,(lw,lh)).get_rect(center=(w//2,int(h*.20))))
        # Each supplied button image is a separate, clickable control.
        specs=[('play_icon',.43),('settings_icon',.59),('exit_icon',.75)]
        self._menu_hitboxes=[]
        for i,(key,cy) in enumerate(specs):
            asset=self.trimmed(self.assets.get(key))
            if not asset: continue
            iw=min(190,int(w*.25)); ih=max(1,int(iw*asset.get_height()/asset.get_width()))
            image=self.scaled(asset,(iw,ih)); rect=image.get_rect(center=(w//2,int(h*cy)))
            self.screen.blit(image,rect)
            self._menu_hitboxes.append((rect,i))
        if not self._menu_hitboxes:
            self._menu_hitboxes = []
            for i, (label, cy) in enumerate((('PLAY', .44), ('SETTINGS', .59), ('EXIT', .74))):
                rect = pygame.Rect(0, 0, min(300, int(w*.48)), 54)
                rect.center = (w//2, int(h*cy))
                pygame.draw.rect(self.screen, (62, 112, 69) if i == self.menu_sel else (50, 73, 56), rect, border_radius=13)
                pygame.draw.rect(self.screen, (223, 202, 135), rect, 2, border_radius=13)
                label_s = self.font.render(label, True, (255, 239, 197))
                self.screen.blit(label_s, label_s.get_rect(center=rect.center))
                self._menu_hitboxes.append((rect, i))

    def draw_chapter_select(self):
        w, h = self.screen.get_size()
        self.screen.fill((82, 49, 29))
        for y in range(h):
            t = y/max(1, h-1)
            pygame.draw.line(self.screen, (int(112-32*t), int(69-22*t), int(40-12*t)), (0, y), (w, y))

        # The supplied page image is cropped to its actual opaque paper bounds.
        page = self.trimmed(self.assets.get('pages'))
        paper_rect = pygame.Rect(int(w*.43), int(h*.08), int(w*.48), int(h*.84))
        if page:
            scale = min(paper_rect.width/page.get_width(), paper_rect.height/page.get_height())
            size = (max(1, int(page.get_width()*scale)), max(1, int(page.get_height()*scale)))
            page_sprite = self.scaled(page, size)
            paper_rect = page_sprite.get_rect(center=(int(w*.67), int(h*.50)))
            self.screen.blit(page_sprite, paper_rect)

        chapter = self.chapter_index
        titles = ['CHAPTER 1', 'CHAPTER 2', 'CHAPTER 3']
        names = ['Green Valley', 'Crystal Caves & Frozen Falls', 'Ember Hollow']
        descriptions = [
            'Roll over hills and ramps, choose the tunnel or the hilltop and find the hidden ledge. Collect 15 of the 30 eggs to open the house.',
            'A long journey: bounce through the crystal caves and pull the levers, then step out onto slippery ice. Float, ride the wind to the icy summit, break the colour machine and find the stone sphere. Collect 30 of the 60 eggs.',
            'Press E to become a stone ball: smash rock piles and dive under walls. Float over the lava on the wind, climb to the summit, break the last machine and reach home.'
        ]
        # Keep the chapter illustration in the free left-hand space, independent of resolution.
        art = self.trimmed(self.assets.get(('chapter1', 'chapter2', 'stone_sphere')[chapter]))
        if art:
            maxw, maxh = int(w*.27), int(h*.47)
            scale = min(maxw/art.get_width(), maxh/art.get_height())
            size = (max(1, int(art.get_width()*scale)), max(1, int(art.get_height()*scale)))
            sprite = self.scaled(art, size)
            self.screen.blit(sprite, sprite.get_rect(center=(int(w*.22), int(h*.49))))

        # All text is positioned relative to the actual paper rectangle, not screen fractions.
        content = paper_rect.inflate(-int(paper_rect.width*.20), -int(paper_rect.height*.20))
        content.top += int(paper_rect.height*.025)
        content.height -= int(paper_rect.height*.05)
        center_x = content.centerx
        title_font = self.big if w >= 760 else self.font
        title = title_font.render(titles[chapter], True, (68, 43, 28))
        if title.get_width() > content.width:
            title = pygame.transform.smoothscale(title, (content.width, title.get_height()))
        self.screen.blit(title, title.get_rect(center=(center_x, content.top+title.get_height()//2+7)))
        name = self.font.render(names[chapter], True, (74, 54, 37))
        if name.get_width() > content.width:
            name = pygame.transform.smoothscale(name, (content.width, name.get_height()))
        self.screen.blit(name, name.get_rect(center=(center_x, content.top+title.get_height()+name.get_height()+18)))

        body_top = content.top + title.get_height() + name.get_height() + 37
        body_font = self.small
        words = descriptions[chapter].split()
        lines, line = [], ''
        for word in words:
            candidate = (line+' '+word).strip()
            if body_font.size(candidate)[0] > content.width and line:
                lines.append(line); line = word
            else:
                line = candidate
        if line: lines.append(line)
        leading = max(18, body_font.get_linesize()+3)
        max_lines = max(1, int((content.bottom-body_top-95)/leading))
        for row, line in enumerate(lines[:max_lines]):
            surf = body_font.render(line, True, (63, 53, 42))
            self.screen.blit(surf, surf.get_rect(center=(center_x, body_top+row*leading+surf.get_height()//2)))

        score_y = min(content.bottom-58, body_top+min(len(lines), max_lines)*leading+22)
        if chapter < 2:
            total, need = (30, 15) if chapter == 0 else (60, 30)
            count = min(total, self.best_collected.get(chapter+1, 0))
            score = self.font.render(f'Score: {count} / {total}     Required: {need}', True, (58, 43, 31))
            if score.get_width() > content.width:
                score = self.small.render(f'Score: {count}/{total}   Required: {need}', True, (58, 43, 31))
            self.screen.blit(score, score.get_rect(center=(center_x, score_y)))
        else:
            label = self.small.render('USE THE STONE SKILL', True, (112, 48, 30))
            self.screen.blit(label, label.get_rect(center=(center_x, score_y)))

        unlocked = chapter+1 <= self.unlocked
        if not unlocked:
            veil = pygame.Surface(content.size, pygame.SRCALPHA)
            veil.fill((35, 25, 20, 105))
            self.screen.blit(veil, content.topleft)
            lock = self.font.render('LOCKED', True, (255, 226, 183))
            self.screen.blit(lock, lock.get_rect(center=(center_x, content.bottom-40)))
        self._chapter_hitboxes = []
        for key, cx, delta in [('left_arrow', .08, -1), ('right_arrow', .92, 1)]:
            arrow = self.trimmed(self.assets.get(key))
            if arrow:
                sprite = self.scaled(arrow, (42, 42))
                rect = sprite.get_rect(center=(int(w*cx), h//2))
                self.screen.blit(sprite, rect)
                self._chapter_hitboxes.append((rect.inflate(18, 18), delta))
        if not self._chapter_hitboxes:
            left_rect = pygame.Rect(22, h//2-28, 56, 56)
            right_rect = pygame.Rect(w-78, h//2-28, 56, 56)
            for rect, label, delta in ((left_rect, '<', -1), (right_rect, '>', 1)):
                pygame.draw.rect(self.screen,(67,91,66),rect,border_radius=10)
                pygame.draw.rect(self.screen,(231,210,154),rect,2,border_radius=10)
                glyph=self.big.render(label,True,(255,239,197))
                self.screen.blit(glyph,glyph.get_rect(center=rect.center))
                self._chapter_hitboxes.append((rect,delta))
        back = self.small.render('ESC / BACKSPACE: MAIN MENU     ENTER: PLAY CHAPTER', True, (250, 226, 193))
        self.screen.blit(back, back.get_rect(center=(w//2, h-18)))
        self.chapter_locked = not unlocked

    def draw_settings(self):
        w, h = self.screen.get_size()
        self.screen.fill((48, 38, 31))
        for y in range(h):
            t = y/max(1, h-1)
            pygame.draw.line(self.screen, (int(78-22*t), int(54-18*t), int(38-12*t)), (0, y), (w, y))
        panel_w = min(520, max(300, w-32)); panel_h = min(410, max(300, h-32))
        panel_rect = pygame.Rect((w-panel_w)//2, (h-panel_h)//2, panel_w, panel_h)
        panel(self.screen, panel_rect, 245)
        heading = self.big.render('SETTINGS', True, (255, 218, 145))
        self.screen.blit(heading, heading.get_rect(center=(panel_rect.centerx, panel_rect.top+55)))
        self._settings_hitboxes = []
        rows = [
            ('MUSIC', self.audio.music_enabled, self.audio.music_volume),
            ('SOUND EFFECTS', self.audio.sfx_enabled, self.audio.sfx_volume),
        ]
        for i, (label, enabled, volume) in enumerate(rows):
            cy = panel_rect.top+int(panel_rect.height*.33)+i*int(panel_rect.height*.25)
            title = self.font.render(label, True, (236, 230, 211))
            self.screen.blit(title, (panel_rect.left+42, cy-24))
            toggle_rect = pygame.Rect(panel_rect.right-118, cy-30, 82, 38)
            pygame.draw.rect(self.screen, (59, 135, 86) if enabled else (112, 76, 67), toggle_rect, border_radius=12)
            state = self.small.render('ON' if enabled else 'OFF', True, (255,255,255))
            self.screen.blit(state, state.get_rect(center=toggle_rect.center))
            self._settings_hitboxes.append((toggle_rect, ('toggle', i)))
            bar = pygame.Rect(panel_rect.left+28, cy+22, panel_rect.width-56, 12)
            pygame.draw.rect(self.screen, (79, 72, 65), bar, border_radius=6)
            fill = bar.copy(); fill.width = int(bar.width*volume)
            pygame.draw.rect(self.screen, (231, 174, 82), fill, border_radius=6)
            knob_x = bar.left+int(bar.width*volume)
            pygame.draw.circle(self.screen, (255, 236, 190), (knob_x, bar.centery), 10)
            self._settings_hitboxes.append((bar, ('volume', i)))
            if i == 1:
                note = self.small.render('SFX volume controls the supplied win.ogg jingle.', True, (173, 157, 137))
                self.screen.blit(note, note.get_rect(center=(panel_rect.centerx, cy+51)))
        back = self.font.render('BACK', True, (255, 221, 145) if self.menu_sel == 3 else (225, 231, 219))
        back_rect = back.get_rect(center=(panel_rect.centerx, panel_rect.bottom-42))
        self.screen.blit(back, back_rect)
        self._settings_hitboxes.append((back_rect.inflate(30, 18), ('back', 3)))
        hint = self.small.render('UP / DOWN: SELECT    LEFT / RIGHT: ADJUST    ENTER: TOGGLE', True, (190, 190, 177))
        self.screen.blit(hint, hint.get_rect(center=(w//2, h-22)))

    def start_selected_chapter(self,index):
        number=index+1
        if number>self.unlocked:
            self.chapter_notice='This chapter is locked. Collect at least half the eggs in the previous chapter.'
            self.chapter_notice_timer=2.8
            return
        self.load_stage(number); self.state='game'; self._accumulator=0.0

    def handle_mouse(self,pos):
        if self.state=='menu':
            for rect,index in getattr(self,'_menu_hitboxes',[]):
                if rect.collidepoint(pos):
                    self.menu_sel=index; self.audio.event('gate')
                    if index==0: self.state='chapter_select'; self.chapter_index=0
                    elif index==1: self.state='settings'; self.menu_sel=0
                    else: pygame.event.post(pygame.event.Event(pygame.QUIT))
                    return
        elif self.state=='settings':
            for rect, action in getattr(self, '_settings_hitboxes', []):
                if rect.collidepoint(pos):
                    kind, index = action
                    if kind == 'toggle' and index == 0:
                        self.menu_sel=0; self.audio.set_music_enabled(not self.audio.music_enabled)
                        if self.audio.music_enabled and self.state != 'game': self.sync_music()
                        self.save_settings()
                    elif kind == 'toggle' and index == 1:
                        self.menu_sel=0; self.audio.set_sfx_enabled(not self.audio.sfx_enabled); self.save_settings()
                    elif kind == 'volume':
                        self.menu_sel=index+1
                        ratio = max(0.0, min(1.0, (pos[0]-rect.left)/max(1,rect.width)))
                        if index == 0: self.audio.set_music_volume(ratio)
                        else: self.audio.set_sfx_volume(ratio)
                        self.save_settings()
                    elif kind == 'back': self.state='menu'; self.menu_sel=0
                    return
        elif self.state=='chapter_select':
            for rect,delta in getattr(self,'_chapter_hitboxes',[]):
                if rect.collidepoint(pos):
                    self.chapter_index=max(0,min(self.LAST_STAGE-1,self.chapter_index+delta)); self.audio.event('gate'); return
            if self.chapter_locked:
                self.chapter_notice='This chapter is locked. Collect 15 of 30 eggs in the previous chapter.'
                self.chapter_notice_timer=2.5
            else:
                self.start_selected_chapter(self.chapter_index)
        elif self.state in ('pause','stage_clear','victory'):
            for rect,index in getattr(self,'_screen_menu_hitboxes',[]):
                if rect.collidepoint(pos):
                    self.menu_sel=index
                    self.menu_event(pygame.K_RETURN)
                    return

    def run(self):
        running=True; fixed_dt=1.0/120.0
        while running:
            frame_dt=min(self.clock.tick(FPS)/1000.0,0.05); keys=pygame.key.get_pressed()
            for e in pygame.event.get():
                if e.type==pygame.QUIT: running=False
                elif e.type==pygame.VIDEORESIZE:
                    self.screen=pygame.display.set_mode(e.size,pygame.RESIZABLE); self.camera.width,self.camera.height=e.size
                    self._background_cache.clear()
                elif e.type==pygame.MOUSEBUTTONDOWN and e.button==1:
                    self.handle_mouse(e.pos)
                elif e.type==pygame.MOUSEMOTION:
                    if self.state=='menu':
                        for rect,index in getattr(self,'_menu_hitboxes',[]):
                            if rect.collidepoint(e.pos): self.menu_sel=index
                    elif self.state=='settings':
                        for rect,action in getattr(self,'_settings_hitboxes',[]):
                            if rect.collidepoint(e.pos):
                                self.menu_sel=action[1] if action[0]=='back' else (action[1]+1 if action[0]=='volume' else action[1]); break
                    elif self.state in ('pause','stage_clear','victory'):
                        for rect,index in getattr(self,'_screen_menu_hitboxes',[]):
                            if rect.collidepoint(e.pos): self.menu_sel=index; break
                elif e.type==pygame.KEYDOWN:
                    if self.state=='chapter_select' and e.key in (pygame.K_ESCAPE,pygame.K_BACKSPACE): self.state='menu'; self.menu_sel=0
                    elif self.state=='game' and e.key==pygame.K_ESCAPE: self.state='pause'; self.menu_sel=0; self._accumulator=0.0
                    elif self.state=='pause' and e.key==pygame.K_ESCAPE: self.state='game'; self.menu_sel=0
                    elif self.state=='settings' and e.key==pygame.K_ESCAPE: self.state='menu'; self.menu_sel=0
                    elif self.state in ('menu','pause','stage_clear','victory','settings','chapter_select'):
                        self.menu_event(e.key)
            self.sync_music()
            if self.state=='game':
                self._accumulator=min(self._accumulator+frame_dt,0.10)
                while self._accumulator>=fixed_dt:
                    self.update_game(fixed_dt,keys); self._accumulator-=fixed_dt
                    if self.state!='game': self._accumulator=0.0; break
                self.draw_scene(); self.draw_hud(); self.draw_skill_hint(); self.draw_notice()
            else:
                self._accumulator=0.0
                if self.state=='menu':
                    self.draw_main_menu()
                elif self.state=='chapter_select':
                    self.draw_chapter_select()
                elif self.state=='settings':
                    self.draw_settings()
                else:
                    self.draw_scene()
                    if self.state=='pause': self.draw_pause_menu()
                    elif self.state=='stage_clear':
                        sub=('New skill: STONE BALL! Press E in chapter 3 to transform.' if self.data.get('exit_kind')=='stone'
                             else f'Collected {self.collected} / {len(self.orbs)} white eggs')
                        self.centered('STAGE COMPLETE',sub,['NEXT STAGE','REPLAY STAGE','MAIN MENU'],self.menu_sel)
                    elif self.state=='victory': self.centered('VICTORY!','You broke the machine and saved the colours!',['PLAY AGAIN','MAIN MENU','QUIT'],self.menu_sel)
            pygame.display.flip()
        self.audio.stop_music(); pygame.quit()

    def sync_music(self):
        """Keep the supplied tracks matched to the screen: start.ogg on the menus,
        main.ogg while playing, paused (not restarted) while the pause panel is open.
        Stage-clear and victory stay quiet after their win.ogg jingle."""
        if self.state in ('menu', 'chapter_select', 'settings'):
            self.audio.set_music_duck(1.0)
            self.audio.music('menu')
        elif self.state == 'game':
            if self.audio.paused:
                self.audio.resume_music()
            else:
                self.audio.music(self.stage)
        elif self.state == 'pause':
            self.audio.pause_music()

    def menu_event(self,key):
        if self.state == 'settings':
            if key in (pygame.K_LEFT, pygame.K_a, pygame.K_RIGHT, pygame.K_d):
                delta = -0.05 if key in (pygame.K_LEFT, pygame.K_a) else 0.05
                if self.menu_sel == 0:
                    self.audio.set_music_enabled(not self.audio.music_enabled)
                    if self.audio.music_enabled: self.sync_music()
                    self.save_settings()
                elif self.menu_sel == 1: self.change_setting_volume('music', delta)
                elif self.menu_sel == 2: self.change_setting_volume('sfx', delta)
                return
            if key in (pygame.K_UP, pygame.K_w): self.menu_sel = (self.menu_sel-1) % 4; return
            if key in (pygame.K_DOWN, pygame.K_s): self.menu_sel = (self.menu_sel+1) % 4; return
            if key not in (pygame.K_RETURN, pygame.K_SPACE): return
            if self.menu_sel == 0:
                self.audio.set_music_enabled(not self.audio.music_enabled)
                if self.audio.music_enabled: self.sync_music()
                self.save_settings()
            elif self.menu_sel == 3: self.state='menu'; self.menu_sel=0
            return
        count={'menu':3,'pause':3,'stage_clear':3,'victory':3,'settings':4,'chapter_select':1}[self.state]
        if self.state=='chapter_select' and key in (pygame.K_LEFT,pygame.K_a):
            self.chapter_index=max(0,self.chapter_index-1); self.audio.event('gate'); return
        if self.state=='chapter_select' and key in (pygame.K_RIGHT,pygame.K_d):
            self.chapter_index=min(self.LAST_STAGE-1,self.chapter_index+1); self.audio.event('gate'); return
        if key in (pygame.K_UP,pygame.K_w,pygame.K_LEFT): self.menu_sel=(self.menu_sel-1)%count
        elif key in (pygame.K_DOWN,pygame.K_s,pygame.K_RIGHT): self.menu_sel=(self.menu_sel+1)%count
        elif key not in (pygame.K_RETURN,pygame.K_SPACE): return
        state=self.state; i=self.menu_sel; self.menu_sel=0
        if state=='menu':
            if i==0: self.state='chapter_select'; self.menu_sel=0
            elif i==1: self.state='settings'
            else: pygame.event.post(pygame.event.Event(pygame.QUIT))
        elif state=='chapter_select':
            self.start_selected_chapter(self.chapter_index)
        elif state=='pause':
            if i==0: self.state='game'
            elif i==1: self.load_stage(self.stage); self.state='game'
            else: self.state='menu'
        elif state=='stage_clear':
            if i==0: self.load_stage(self.stage+1); self.state='game'
            elif i==1: self.load_stage(self.stage); self.state='game'
            else: self.state='menu'
        elif state=='victory':
            if i==0: self.load_stage(1); self.state='game'
            elif i==1: self.state='menu'
            else: pygame.event.post(pygame.event.Event(pygame.QUIT))
