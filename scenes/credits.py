import pygame
from game import config
from game.scene_manager import Scene
from ui.typography import BODY, SMALL, HEAD, BIG, TINY


class CreditsScene(Scene):
    def __init__(self, game, from_menu=True):
        super().__init__(game)
        self.from_menu = from_menu; self.y = float(config.VIRTUAL_H); self.t = 0.0

    def enter(self):
        self.game.audio.music("ending")

    def finish(self):
        if self.from_menu: self.game.scenes.pop()
        else:
            from .main_menu import MainMenuScene
            self.game.change_scene(lambda: MainMenuScene(self.game))

    def handle_event(self, ev):
        if ev.type == pygame.KEYDOWN and ev.key in (pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_SPACE, pygame.K_e): self.finish()

    def update(self, dt):
        self.t += dt; self.y -= 22 * dt
        total = 60 + len(self.game.story["credits"]) * 40
        if self.y < -total: self.finish()

    def draw(self, surf):
        g = self.game; W, H = config.VIRTUAL_W, config.VIRTUAL_H
        bg = g.assets.image("environments/backgrounds/ch4_bedroom.png", False)
        surf.blit(bg, (-int(self.t * 6) % max(1, bg.get_width() - W), 0))
        dim = pygame.Surface((W, H), pygame.SRCALPHA); dim.fill((6, 4, 18, 205)); surf.blit(dim, (0, 0))
        y = self.y
        logo = g.assets.image("ui/logo.png"); surf.blit(pygame.transform.scale(logo, (logo.get_width() * 2, logo.get_height() * 2)), (W // 2 - logo.get_width(), y)); y += 80
        for head, sub in g.story["credits"][1:]:
            g.typo.draw(surf, head, (W // 2, y), BODY, config.CYAN, align="center"); y += 13
            if sub: g.typo.draw(surf, sub, (W // 2, y), BODY, config.OFFWHITE, align="center")
            y += 27
        g.typo.draw(surf, "ESC to skip", (W - 4, H - 11), TINY, (120, 126, 160), align="right")
