import math
import pygame
from game import config


class Switch:
    """Physical lever: PLAYER ONLY (echoes cannot use it)."""
    kind = "switch"; w, h = 12, 16
    def __init__(self, d):
        self.id = d["id"]; self.x = d["x"]; self.y = d["y"] - self.h; self.on = False
    @property
    def rect(self): return (self.x, self.y, self.w, self.h)
    def draw(self, surf, cam, assets, t):
        surf.blit(assets.object("switch_on" if self.on else "switch_off"), (self.x - cam[0], self.y - cam[1]))


class EchoSwitch:
    """Panel pressed with E by the player OR replayed by an Echo. Optional auto-off timer."""
    kind = "eswitch"; w, h = 14, 18
    def __init__(self, d):
        self.id = d["id"]; self.x = d["x"]; self.y = d["y"] - self.h
        self.time = d.get("time", 0); self.on = False; self.remaining = 0.0
    @property
    def rect(self): return (self.x, self.y, self.w, self.h)
    def draw(self, surf, cam, assets, t):
        surf.blit(assets.object("eswitch_on" if self.on else "eswitch_off"), (self.x - cam[0], self.y - cam[1]))
        if self.on and self.time:
            frac = max(0.0, self.remaining / self.time)
            surf.fill(config.CYAN, (self.x - cam[0], self.y - 3 - cam[1], int(self.w * frac), 1))


class Mural:
    """Graffiti mechanism: complete when every zone is occupied at the same time (player and/or echoes).
    Once complete the painting changes and (if latched) stays complete."""
    kind = "mural"
    def __init__(self, d):
        self.id = d["id"]; self.zones = [tuple(z) for z in d["zones"]]
        self.art = d["art"]; self.art_rev = d["art_rev"]; self.x, self.y = d["x"], d["y"]
        self.latch = d.get("latch", True); self.complete = False; self.filled = [False] * len(self.zones)
        self.reveal_t = 0.0
    def zone_rect(self, i):
        x, y, w = self.zones[i]
        return (x + 2, y - 8, w - 4, 10)
    def draw_floor(self, surf, cam, assets, t):
        for i, (x, y, w) in enumerate(self.zones):
            col = config.CYAN if self.filled[i] or self.complete else (60, 90, 120)
            pulse = 0.6 + 0.4 * math.sin(t * 3 + i)
            c = tuple(int(v * (1 if self.filled[i] else pulse)) for v in col)
            pygame.draw.rect(surf, c, (x - cam[0], y - 2 - cam[1], w, 2))
            pygame.draw.rect(surf, c, (x - cam[0], y - 7 - cam[1], 1, 5)); pygame.draw.rect(surf, c, (x + w - 1 - cam[0], y - 7 - cam[1], 1, 5))
    def draw_wall(self, surf, cam, assets, t):
        self.reveal_t = min(1.0, self.reveal_t + 0.02) if self.complete else max(0.0, self.reveal_t - 0.05)
        art = assets.graffiti(self.art_rev if self.complete else self.art)
        surf.blit(art, (self.x - cam[0], self.y - cam[1]))
