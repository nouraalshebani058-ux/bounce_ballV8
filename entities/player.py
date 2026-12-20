"""Player controller: fixed-step movement, stable collisions and sprite-state animation."""
import math
import pygame
from engine.physics import Body, resolve_circle_rect, clamp_world_bounds
from engine.terrain import surface_y
from engine.animation import AnimationState
from settings import GRAVITY
from engine.assets import optional_image


class Player:
    def __init__(self, x, y):
        self.body = Body(x, y)
        self.anim = AnimationState()
        self.angle = 0.0
        self.normal_sprite = optional_image('processed/ball_normal.png', 'proocesed_pics/normal.png')
        self.open_sprite = optional_image('processed/player.png', 'proocesed_pics/open_eyes.png')
        self.happy_sprite = optional_image('processed/happy.png', 'proocesed_pics/happy_ball.png')
        self.hurt_sprite = optional_image('processed/hurt.png', 'proocesed_pics/ball_hurted.png')
        self.dizzy_sprite = optional_image('processed/dizzy.png', 'proocesed_pics/dizzy_ball.png')
        # Stone form: a heavy rock ball that sinks, ignores wind and smashes rock piles.
        self.stone_sprite = optional_image('proocesed_pics/Stone_Sphere.png')
        self.stone = False
        self.sprite_size = (58, 58)
        self.dizzy_timer = 0.0
        self.hurt_timer = 0.0
        self.invulnerable = 0.0
        self.idle_time = 0.0
        self.blink_timer = 0.0
        self.eyes_closed = False
        self.last_ground = False
        self._rotated_cache = {}
        self._sprite_cache = {}
        for name, sprite in (('normal', self.normal_sprite), ('open', self.open_sprite), ('happy', self.happy_sprite), ('hurt', self.hurt_sprite), ('dizzy', self.dizzy_sprite), ('stone', self.stone_sprite)):
            if sprite:
                bounds = sprite.get_bounding_rect(min_alpha=48)
                if bounds.width > 0 and bounds.height > 0:
                    sprite = sprite.subsurface(bounds).copy()
                scale = min(self.sprite_size[0] / sprite.get_width(), self.sprite_size[1] / sprite.get_height())
                size = (max(1, int(sprite.get_width() * scale)), max(1, int(sprite.get_height() * scale)))
                self._sprite_cache[name] = pygame.transform.smoothscale(sprite, size)
        self._shadow = pygame.Surface((58, 16), pygame.SRCALPHA)
        pygame.draw.ellipse(self._shadow, (0, 0, 0, 62), (0, 0, 58, 16))

    def update(self, dt, keys, level, platforms):
        b = self.body
        # Injury recovery is a locked animation state: no player input is accepted.
        if self.hurt_timer > 0:
            self.hurt_timer = max(0.0, self.hurt_timer - dt)
            self.dizzy_timer = max(0.0, self.dizzy_timer - dt)
            self.invulnerable = max(0.0, self.invulnerable - dt)
            b.vx = 0.0
            b.vy = 0.0
            return False, False

        was_ground = b.on_ground
        previous_y = b.y
        b.on_ground = False
        self.dizzy_timer = max(0.0, self.dizzy_timer - dt)
        self.invulnerable = max(0.0, self.invulnerable - dt)

        direction = int(keys[pygame.K_RIGHT] or keys[pygame.K_d]) - int(keys[pygame.K_LEFT] or keys[pygame.K_a])
        accel = (1750 if was_ground else 920) * (0.7 if self.stone else 1.0) * (0.8 if level.get('ice') else 1.0)
        if direction:
            b.vx += direction * accel * dt
            self.idle_time = 0.0
            self.eyes_closed = False
            self.blink_timer = 0.0
        else:
            # Ice levels keep the ball sliding: much less ground friction.
            grip = 1.5 if level.get('ice') else 8.2
            b.vx *= max(0.0, 1.0 - (grip if was_ground else 1.0) * dt)
            if was_ground and abs(b.vx) < 12:
                self.idle_time += dt
                self.blink_timer += dt
                if self.blink_timer >= 2.2:
                    self.eyes_closed = not self.eyes_closed
                    self.blink_timer = 0.0
            else:
                self.idle_time = 0.0
                self.eyes_closed = False
                self.blink_timer = 0.0

        top_speed = 290.0 if self.stone else 350.0
        b.vx = max(-top_speed, min(top_speed, b.vx))
        b.vy = min(1100.0, b.vy + GRAVITY * dt)
        b.jump_buffer = max(0.0, b.jump_buffer - dt)
        b.coyote = max(0.0, b.coyote - dt)
        if keys[pygame.K_SPACE] or keys[pygame.K_UP] or keys[pygame.K_w]:
            b.jump_buffer = 0.12
        if was_ground:
            b.coyote = 0.11
        jumped = False
        if b.jump_buffer and (was_ground or b.coyote > 0):
            b.vy = -560.0 if self.stone else -700.0
            b.on_ground = False
            b.coyote = 0.0
            b.jump_buffer = 0.0
            jumped = True

        # Small physics substeps prevent tunnelling through narrow platforms and walls.
        steps = max(1, min(16, int(max(abs(b.vx), abs(b.vy)) * dt / 5.0) + 1))
        step = dt / steps
        world_width = float(level.get('world', {}).get('w', 100000))
        for _ in range(steps):
            b.on_ground = False
            old_y = b.y
            b.x += b.vx * step
            b.y += b.vy * step
            terrain_items = level.get('terrain', [])
            active_terrain = None
            for item in terrain_items:
                if len(item) < 4:
                    continue
                kind, tx, ty, tw = item[:4]
                if tx <= b.x <= tx + tw:
                    active_terrain = item
                    break

            for p in platforms:
                # Do not let the flat floor collide underneath a dip, hump or ramp.
                is_floor = p[3] > 60 and len(p) < 5
                if active_terrain is not None and is_floor and p[0] <= b.x <= p[0] + p[2]:
                    continue
                resolve_circle_rect(b, pygame.Rect(int(p[0]), int(p[1]), int(p[2]), int(p[3])), old_y)

            if active_terrain is not None and b.vy >= 0:
                surface_y = self.terrain_surface(active_terrain, b.x)
                if b.y + b.radius >= surface_y and b.y - b.radius <= surface_y + b.radius + 8:
                    b.y = surface_y - b.radius
                    b.vy = 0.0
                    b.on_ground = True
            # Hard world bounds: this is a physical boundary, not a decorative wall sprite.
            clamp_world_bounds(b, world_width)

        if b.on_ground:
            b.coyote = 0.11
        self.angle += b.vx * dt / max(1.0, b.radius)
        landed = not self.last_ground and b.on_ground and previous_y < b.y
        self.anim.update(dt, b.vx, b.on_ground, landed)
        self.last_ground = b.on_ground
        return landed, jumped

    @staticmethod
    def terrain_surface(item, world_x):
        return surface_y(item, world_x)

    def draw(self, surf, camera):
        b = self.body
        x, y = int(b.x - camera.x), int(b.y - camera.y)
        surf.blit(self._shadow, (x - 29, y + b.radius - 2))
        if self.stone and self.hurt_timer <= 0 and self._sprite_cache.get('stone'):
            sprite = self._sprite_cache.get('stone')
        elif self.hurt_timer > 0 and self.hurt_sprite:
            sprite = self._sprite_cache.get('hurt')
        elif self.dizzy_timer > 0 and self.dizzy_sprite:
            sprite = self._sprite_cache.get('dizzy')
        elif abs(b.vx) > 45 and self.normal_sprite:
            sprite = self._sprite_cache.get('normal')
        elif self.idle_time > 1.8 and self.happy_sprite:
            sprite = self._sprite_cache.get('happy')
        elif self.eyes_closed and self.happy_sprite:
            sprite = self._sprite_cache.get('happy')
        else:
            sprite = self._sprite_cache.get('open') or self._sprite_cache.get('normal')
        if not sprite:
            # Asset-independent polished ball fallback keeps gameplay fully visible.
            pygame.draw.circle(surf, (25, 54, 47), (x, y+2), b.radius+2)
            pygame.draw.circle(surf, (226, 65, 48) if self.hurt_timer > 0 else (246, 188, 64), (x, y), b.radius)
            pygame.draw.circle(surf, (255, 224, 151), (x-8, y-9), 8)
            pygame.draw.circle(surf, (255, 250, 221), (x+7, y-5), 7)
            pygame.draw.circle(surf, (38, 47, 43), (x-6, y-7), 3)
            pygame.draw.circle(surf, (38, 47, 43), (x+8, y-4), 3)
            pygame.draw.arc(surf, (115, 55, 40), (x-10, y-1, 21, 14), 0.15, 2.8, 2)
        if sprite:
            if abs(b.vx) > 10 and self.hurt_timer <= 0 and (self.dizzy_timer <= 0 or self.stone):
                angle = int(round((-math.degrees(self.angle) % 360.0) / 5.0) * 5) % 360
                key = (id(sprite), angle)
                rotated = self._rotated_cache.get(key)
                if rotated is None:
                    rotated = pygame.transform.rotate(sprite, angle)
                    self._rotated_cache[key] = rotated
                    if len(self._rotated_cache) > 150:
                        self._rotated_cache.clear()
                sprite = rotated
            surf.blit(sprite, sprite.get_rect(center=(x, y)))
