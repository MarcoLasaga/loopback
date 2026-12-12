import pygame
from game import config
from game.scene_manager import Scene
from ui.buttons import Menu, Item
from ui.menu_components import Confirm, draw_panel
from ui.typography import BODY, HEAD, TINY


class PauseScene(Scene):
    overlay = True

    def __init__(self, game, gameplay):
        super().__init__(game)
        self.gp = gameplay; self.confirm = None; self.t = 0.0
        self.menu = Menu([Item("RESUME", action=self.resume_game), Item("RESTART ROOM", action=self.restart),
                          Item("SETTINGS", action=self.settings), Item("MAIN MENU", action=self.to_menu)],
                         config.VIRTUAL_W // 2, 100, row_h=22, width=200, font=HEAD, align="center")

    def enter(self): self.game.audio.play("ui_select")

    def resume_game(self): self.game.scenes.pop()

    def restart(self):
        self.game.scenes.pop(); self.gp.restart_room()

    def settings(self):
        from .settings import SettingsScene
        self.game.scenes.push(SettingsScene(self.game, overlay=True))

    def to_menu(self):
        def go():
            from .main_menu import MainMenuScene
            self.confirm = None
            self.game.change_scene(lambda: MainMenuScene(self.game))
        self.confirm = Confirm("Return to the main menu? Progress in this room will be lost.", go, lambda: setattr(self, "confirm", None))

    def handle_event(self, ev):
        if self.confirm: self.confirm.handle(ev); return
        if ev.type == pygame.KEYDOWN and (ev.key == pygame.K_ESCAPE or ev.key == pygame.key.key_code(self.game.settings["bindings"]["pause"])):
            self.resume_game(); return
        self.menu.handle(ev, self.game.audio, self.game.to_virtual)

    def update(self, dt): self.t += dt

    def draw(self, surf):
        W, H = config.VIRTUAL_W, config.VIRTUAL_H
        dim = pygame.Surface((W, H), pygame.SRCALPHA); dim.fill((6, 6, 16, 190)); surf.blit(dim, (0, 0))
        draw_panel(surf, (W // 2 - 90, 40, 180, 140), 215, config.YELLOW)
        self.game.typo.draw(surf, "PAUSED", (W // 2, 48), HEAD, config.CYAN, align="center")
        self.menu.draw(surf, self.game.typo, self.t)
        lv = self.gp.room.level
        self.game.typo.draw(surf, f"{lv.id:02d} {lv.name.upper()}", (W // 2, 190), BODY, (170, 176, 210), align="center")
        if self.confirm: self.confirm.draw(surf, self.game.typo, self.t)
