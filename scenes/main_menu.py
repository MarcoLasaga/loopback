import math, random
import pygame
from game import config
from game.scene_manager import Scene
from game.particles import Rain
from ui.buttons import Menu, Item
from ui.menu_components import Confirm, draw_panel
from ui.typography import BODY, SMALL, HEAD, BIG, TINY


class MainMenuScene(Scene):
    def __init__(self, game):
        super().__init__(game)
        self.t = 0.0
        self.rain = Rain(120, -22)
        self.confirm = None
        self.build()

    def build(self):
        g = self.game; items = []
        if g.save.has_progress():
            items.append(Item("CONTINUE", action=self.do_continue))
        items += [Item("NEW GAME", action=self.do_new), Item("LEVEL SELECT", action=self.do_select),
                  Item("SETTINGS", action=self.do_settings), Item("CREDITS", action=self.do_credits), Item("QUIT", action=g.quit)]
        self.menu = Menu(items, config.VIRTUAL_W // 2, 150, row_h=19, width=200, font=HEAD, align="center")

    def enter(self):
        self.game.audio.music("menu"); self.game.audio.ambient({"rain": 0.5})
        self.build()

    def resume(self):
        self.build(); self.enter()

    def do_continue(self):
        from .gameplay import GameplayScene
        lid = min(self.game.save.data["current"], self.game.save.data["unlocked"])
        self.game.change_scene(lambda: GameplayScene(self.game, lid, chapter_card=self._first_of_chapter(lid)))

    @staticmethod
    def _first_of_chapter(lid):
        return any(info["levels"][0] == lid for info in config.CHAPTERS.values())

    def do_new(self):
        def start():
            from .gameplay import GameplayScene
            self.confirm = None
            self.game.save.new_game(); self.game.seen_intros.clear()
            self.game.change_scene(lambda: GameplayScene(self.game, 1, chapter_card=True))
        if self.game.save.has_progress():
            self.confirm = Confirm("Start a new game? Your saved progress will be erased.", start, lambda: setattr(self, "confirm", None))
        else:
            start()

    def do_select(self):
        from .level_select import LevelSelectScene
        self.game.scenes.push(LevelSelectScene(self.game))

    def do_settings(self):
        from .settings import SettingsScene
        self.game.scenes.push(SettingsScene(self.game))

    def do_credits(self):
        from .credits import CreditsScene
        self.game.scenes.push(CreditsScene(self.game, from_menu=True))

    def handle_event(self, ev):
        if self.confirm:
            self.confirm.handle(ev); return
        self.menu.handle(ev, self.game.audio, self.game.to_virtual)

    def update(self, dt):
        self.t += dt; self.rain.update(dt)

    def draw(self, surf):
        g = self.game; a = g.assets; W, H = config.VIRTUAL_W, config.VIRTUAL_H
        bg = a.image("environments/backgrounds/ch1_alley_dusk.png", False)
        off = int((math.sin(self.t * 0.12) * 0.5 + 0.5) * (bg.get_width() - W))
        surf.blit(bg, (-off, 0))
        shade = pygame.Surface((W, H), pygame.SRCALPHA); shade.fill((8, 6, 22, 120)); surf.blit(shade, (0, 0))
        # flickering neon on the logo
        logo = a.image("ui/logo.png")
        lw = logo.get_width() * 2; lh = logo.get_height() * 2
        big = pygame.transform.scale(logo, (lw, lh))
        flick = 0 if (int(self.t * 9) % 23 == 0) else 1
        y = 38 + int(math.sin(self.t * 1.6) * 2)
        glowc = pygame.Surface((lw + 20, lh + 20), pygame.SRCALPHA)
        surf.blit(big, (W // 2 - lw // 2, y))
        kite = a.image("graffiti/tag_kite_small.png")
        surf.blit(kite, (W // 2 + lw // 2 - 14, y - 8 + int(math.sin(self.t * 2.2) * 3)))
        g.typo.draw(surf, "a time-loop mystery in Lowline", (W // 2, y + lh + 6), BODY, config.CYAN, align="center")
        self.rain.draw(surf)
        self.menu.draw(surf, g.typo, self.t)
        g.typo.draw(surf, f"v{config.VERSION}", (4, H - 11), TINY, (110, 116, 150))
        g.typo.draw(surf, "W/S + ENTER  or mouse", (W - 4, H - 11), TINY, (110, 116, 150), align="right")
        if self.confirm: self.confirm.draw(surf, g.typo, self.t)
