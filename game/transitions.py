"""Screen transitions: graffiti-stripe wipe, fade and iris."""
import pygame
from . import config


class Transition:
    """Two-phase transition: covers the screen (out), fires callback, uncovers (in)."""
    def __init__(self, kind="wipe", duration=0.55, color=(14, 12, 22), on_mid=None, label=None):
        self.kind, self.dur, self.color, self.on_mid, self.label = kind, duration, color, on_mid, label
        self.t = 0.0; self.fired = False; self.done = False

    @property
    def progress(self):
        # 0..1 cover amount (1 at midpoint)
        h = self.dur / 2
        return min(1.0, self.t / h) if self.t < h else max(0.0, 1.0 - (self.t - h) / h)

    def update(self, dt):
        self.t += dt
        if not self.fired and self.t >= self.dur / 2:
            self.fired = True
            if self.on_mid: self.on_mid()
        if self.t >= self.dur:
            self.done = True

    def draw(self, surf, center=None):
        p = self.progress
        if p <= 0: return
        W, H = config.VIRTUAL_W, config.VIRTUAL_H
        if self.kind == "fade":
            s = pygame.Surface((W, H)); s.fill(self.color); s.set_alpha(int(255 * p)); surf.blit(s, (0, 0))
        elif self.kind == "iris":
            cx, cy = center or (W // 2, H // 2)
            r = int((1 - p) * (W * 0.75))
            s = pygame.Surface((W, H)); s.fill(self.color); s.set_colorkey((255, 0, 255))
            pygame.draw.circle(s, (255, 0, 255), (int(cx), int(cy)), max(0, r))
            surf.blit(s, (0, 0))
        else:  # wipe: slanted stripes sliding in like spray-painted bars
            n = 8; sw = W // n + 18
            for i in range(n):
                local = max(0.0, min(1.0, p * 1.5 - i * 0.07))
                h = int(H * local)
                x = i * (W // n) - 9
                pygame.draw.polygon(surf, self.color, [(x + 12, 0), (x + sw + 12, 0), (x + sw, h), (x, h)])
                if h > 0 and i % 2 == 0:
                    pygame.draw.polygon(surf, config.CYAN if i % 4 == 0 else config.PINK, [(x, h), (x + sw, h), (x + sw, min(H, h + 2)), (x, min(H, h + 2))])
        if self.label and p > 0.85:
            pass
