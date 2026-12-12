import math
import pygame
from game import config
from game.scene_manager import Scene
from ui.typography import BODY, SMALL, HEAD, BIG, TINY


class EndingScene(Scene):
    def __init__(self, game):
        super().__init__(game)
        self.pages = game.story["ending"]; self.i = 0; self.t = 0.0; self.page_t = 0.0; self.done = False
        game.save.add_item("milestones", "ending_seen")

    def enter(self):
        self.game.audio.music("ending"); self.game.audio.ambient({"wind": 0.3})

    def next(self):
        if self.page_t < 1.2: return
        self.i += 1; self.page_t = 0.0
        if self.i >= len(self.pages):
            from .credits import CreditsScene
            self.game.change_scene(lambda: CreditsScene(self.game, from_menu=False), "fade", 1.2)
            self.i = len(self.pages) - 1; self.page_t = -99

    def handle_event(self, ev):
        if ev.type == pygame.KEYDOWN and ev.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_e): self.next()
        if ev.type == pygame.MOUSEBUTTONDOWN: self.next()

    def update(self, dt):
        self.t += dt; self.page_t += dt
        if self.page_t > 7.0: self.next()

    def draw(self, surf):
        g = self.game; W, H = config.VIRTUAL_W, config.VIRTUAL_H
        page = self.pages[min(self.i, len(self.pages) - 1)]
        bg = g.assets.image(f"environments/backgrounds/{page['bg']}.png", False)
        warm = min(1.0, self.i / max(1, len(self.pages) - 1))
        off = int((math.sin(self.t * 0.15) * 0.5 + 0.5) * (bg.get_width() - W))
        surf.blit(bg, (-off, 0))
        tint = pygame.Surface((W, H), pygame.SRCALPHA); tint.fill((int(10 + 90 * warm), int(8 + 40 * warm), int(30 + 10 * warm), 170 - int(70 * warm))); surf.blit(tint, (0, 0))
        y = H // 2 - len(page["lines"]) * 9
        for k, line in enumerate(page["lines"]):
            a = max(0.0, min(1.0, (self.page_t - k * 0.9) / 0.8))
            if a <= 0: continue
            col = tuple(int(c * a) for c in (config.OFFWHITE if not line.startswith(("JUNO", "NICO")) else (config.YELLOW if line.startswith("JUNO") else (150, 220, 150))))
            g.typo.draw(surf, line, (W // 2, y + k * 20), HEAD if k == 0 and len(page["lines"]) < 3 else BODY, col, align="center")
        if self.i == len(self.pages) - 1 and self.page_t > 3:
            g.typo.draw(surf, "THE END", (W // 2, H - 50), BIG, config.YELLOW, align="center")
        g.typo.draw(surf, "ENTER", (W - 6, H - 11), TINY, (120, 126, 160), align="right")
