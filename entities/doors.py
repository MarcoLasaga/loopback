import pygame
from game import config


class Door:
    """Door / gate that blocks until its `needs` signals are satisfied. `latch` keeps it open afterwards."""
    kind = "door"
    def __init__(self, d):
        self.id = d["id"]; self.x, self.y, self.w, self.h = d["x"], d["y"], d["w"], d["h"]
        self.needs = d["needs"]; self.mode = d.get("mode", "all"); self.latch = d.get("latch", False)
        self.style = d.get("style", "door"); self.open = False; self.open_t = 0.0; self.latched = False
    @property
    def rect(self): return (self.x, self.y, self.w, self.h)
    @property
    def solid(self): return not self.open
    def draw(self, surf, cam, assets, t):
        self.open_t += ((1.0 if self.open else 0.0) - self.open_t) * 0.18
        img = assets.object("gate" if self.style == "gate" else "door")
        visible = int(self.h * (1 - self.open_t))
        if visible <= 1:
            surf.fill((46, 52, 72), (self.x - cam[0], self.y - cam[1], self.w, 2)); return
        for yy in range(0, visible, 16):
            for xx in range(0, self.w, 16):
                surf.blit(img, (self.x + xx - cam[0], self.y + yy - cam[1]), (0, 0, min(16, self.w - xx), min(16, visible - yy)))
        pygame.draw.rect(surf, config.INK, (self.x - cam[0], self.y - cam[1], self.w, visible), 1)
        led = (90, 240, 120) if self.open else (240, 70, 70)
        surf.fill(led, (self.x + self.w // 2 - 1 - cam[0], self.y + 3 - cam[1], 3, 3))
