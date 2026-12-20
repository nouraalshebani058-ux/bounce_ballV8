import math

class Camera:
    def __init__(self, width, height):
        self.x = self.y = 0.0
        self.width, self.height = width, height

    def update(self, target, world_w, world_h, dt):
        # A little look-ahead makes rolling feel responsive without snapping.
        look = max(-34.0, min(34.0, getattr(target, "vx", 0.0) * 0.10))
        tx = target.x - self.width * 0.42 + look
        ty = target.y - self.height * 0.57
        ax = 1.0 - math.exp(-7.0 * dt)
        ay = 1.0 - math.exp(-5.5 * dt)
        self.x += (tx - self.x) * ax
        self.y += (ty - self.y) * ay
        self.x = max(0.0, min(self.x, max(0.0, world_w - self.width)))
        self.y = max(0.0, min(self.y, max(0.0, world_h - self.height)))
