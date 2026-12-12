import random
from . import config


class Camera:
    def __init__(self, level_w, level_h):
        self.w, self.h = level_w, level_h
        self.x = 0.0; self.y = 0.0
        self.shake_t = 0.0; self.shake_amp = 0.0; self.enabled_shake = True
        self.look = 0.0

    def snap(self, tx, ty):
        self.x = self._clamp_x(tx - config.VIRTUAL_W / 2); self.y = self._clamp_y(ty - config.VIRTUAL_H / 2)

    def _clamp_x(self, x):
        return max(0, min(x, max(0, self.w - config.VIRTUAL_W)))

    def _clamp_y(self, y):
        return max(0, min(y, max(0, self.h - config.VIRTUAL_H)))

    def update(self, tx, ty, facing, dt):
        self.look += (facing * 26 - self.look) * min(1, dt * 3)
        gx = self._clamp_x(tx + self.look - config.VIRTUAL_W / 2)
        gy = self._clamp_y(ty - config.VIRTUAL_H * 0.58)
        self.x += (gx - self.x) * min(1, dt * 7)
        self.y += (gy - self.y) * min(1, dt * 5)
        if self.shake_t > 0:
            self.shake_t -= dt

    def shake(self, amp=2.0, t=0.18):
        if self.enabled_shake:
            self.shake_amp, self.shake_t = amp, t

    def offset(self):
        ox = oy = 0
        if self.shake_t > 0:
            ox = random.uniform(-1, 1) * self.shake_amp; oy = random.uniform(-1, 1) * self.shake_amp
        return int(round(self.x + ox)), int(round(self.y + oy))
