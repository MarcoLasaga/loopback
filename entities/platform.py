import math
import pygame
from game import config


class Solid:
    kind = "solid"
    def __init__(self, d, default_style):
        self.x, self.y, self.w, self.h = d[0], d[1], d[2], d[3]
        self.style = d[4] if len(d) > 4 else default_style
    @property
    def rect(self): return (self.x, self.y, self.w, self.h)
    def draw(self, surf, cam, assets):
        surf.blit(assets.platform_surface(self.w, self.h, self.style), (self.x - cam[0], self.y - cam[1]))


class OneWay:
    kind = "oneway"
    def __init__(self, d):
        self.x, self.y, self.w = d[0], d[1], d[2]
        self.h = 6
    @property
    def rect(self): return (self.x, self.y, self.w, self.h)
    def draw(self, surf, cam, assets):
        s = assets.platform_surface(self.w, 6, "metal")
        surf.blit(s, (self.x - cam[0], self.y - cam[1]))
        for xx in range(int(self.x) + 3, int(self.x + self.w) - 2, 12):
            surf.fill((224, 168, 64), (xx - cam[0], self.y + 1 - cam[1], 3, 1))


class Bridge:
    """Solid light-bridge that exists only while its `needs` are satisfied (optionally for `time` seconds)."""
    kind = "bridge"
    def __init__(self, d):
        self.id = d["id"]; self.x, self.y, self.w = d["x"], d["y"], d["w"]; self.h = 8
        self.needs = d["needs"]; self.mode = d.get("mode", "all"); self.time = d.get("time", 0)
        self.active = False; self.remaining = 0.0; self.fade = 0.0
    @property
    def rect(self): return (self.x, self.y, self.w, self.h)
    @property
    def solid(self): return self.active
    def draw(self, surf, cam, assets, t):
        self.fade += ((1.0 if self.active else 0.0) - self.fade) * 0.2
        img = assets.object("bridge")
        if self.fade > 0.55:
            for xx in range(0, self.w, 16):
                surf.blit(img, (self.x + xx - cam[0], self.y - cam[1]), (0, 0, min(16, self.w - xx), 8))
            if self.time and self.active:
                frac = max(0.0, self.remaining / self.time)
                surf.fill(config.CYAN, (self.x - cam[0], self.y + 7 - cam[1], int(self.w * frac), 1))
        else:
            for xx in range(0, self.w, 6):      # dotted ghost so the player can read where it will appear
                if int(t * 3 + xx / 6) % 2 == 0:
                    surf.fill((40, 120, 150), (self.x + xx - cam[0], self.y + 3 - cam[1], 3, 1))


class Elevator:
    kind = "elevator"
    def __init__(self, d):
        self.id = d["id"]; self.x = d["x"]; self.w = d.get("w", 32); self.h = 8
        self.y_dn, self.y_up = d["y0"], d["y1"]
        self.y = float(self.y_dn); self.needs = d["needs"]; self.mode = d.get("mode", "all")
        self.speed = d.get("speed", 45.0); self.dy = 0.0
    @property
    def rect(self): return (self.x, self.y, self.w, self.h)
    def update(self, go_up, dt):
        # rides up only while powered AND someone is standing on it; otherwise it returns to the bottom
        target = self.y_up if go_up else self.y_dn
        old = self.y
        if self.y < target: self.y = min(target, self.y + self.speed * dt)
        elif self.y > target: self.y = max(target, self.y - self.speed * dt)
        self.dy = self.y - old
    def draw(self, surf, cam, assets, t):
        img = assets.object("elevator")
        surf.blit(img, (self.x - cam[0], self.y - cam[1]), (0, 0, min(32, self.w), 8))
        # guide rail
        pygame.draw.line(surf, (46, 50, 64), (self.x + self.w // 2 - cam[0], self.y_up - cam[1]), (self.x + self.w // 2 - cam[0], self.y_dn - cam[1]))
