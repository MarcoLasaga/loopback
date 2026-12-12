import pygame
from game import config
from game.scene_manager import Scene
from ui.buttons import Menu, Item
from ui.menu_components import draw_panel
from ui.typography import BODY, SMALL, HEAD, TINY

LABELS = {"left": "Move left", "right": "Move right", "jump": "Jump", "interact": "Interact", "record": "Record / make Echo",
          "remove": "Remove latest Echo", "reset": "Reset room", "pause": "Pause"}


class SettingsScene(Scene):
    def __init__(self, game, overlay=False):
        super().__init__(game)
        self.overlay = overlay
        g = game; s = g.settings
        def mk(key): return dict(get=lambda k=key: s[k], set_=lambda v, k=key: s.__setitem__(k, v))
        items = [
            Item("AUDIO", section=True),
            Item("Master volume", "slider", **mk("master")), Item("Music volume", "slider", **mk("music")), Item("Effects volume", "slider", **mk("sfx")),
            Item("DISPLAY", section=True),
            Item("Fullscreen (F11)", "toggle", **mk("fullscreen")),
            Item("Window scale", "choice", choices=[1, 2, 3, 4], **mk("scale")),
            Item("Pixel-perfect scaling", "toggle", **mk("integer_scaling")),
            Item("Screen shake", "toggle", **mk("screen_shake")),
            Item("CONTROLS (select to rebind)", section=True),
        ]
        for act, lab in LABELS.items():
            items.append(Item(lab, "key", get=lambda a=act: s["bindings"][a], set_=lambda v, a=act: s["bindings"].__setitem__(a, v)))
        items += [Item("Reset controls to default", action=self.reset_controls), Item("BACK", action=self.back)]
        self.menu = Menu(items, 70, 38, row_h=14, width=340, font=BODY, visible=14)
        self.menu.on_change = lambda it: (g.apply_settings())
        self.t = 0.0

    def reset_controls(self):
        self.game.settings["bindings"].update(config.DEFAULT_SETTINGS["bindings"]); self.game.apply_settings()

    def back(self):
        self.game.apply_settings(); self.game.scenes.pop()

    def handle_event(self, ev):
        if ev.type == pygame.KEYDOWN and ev.key == pygame.K_ESCAPE and self.menu.rebinding is None:
            self.back(); return
        self.menu.handle(ev, self.game.audio, self.game.to_virtual)
        if ev.type == pygame.KEYDOWN and self.menu.rebinding is None:
            self.game.input.set_bindings(self.game.settings["bindings"])

    def update(self, dt): self.t += dt

    def draw(self, surf):
        g = self.game; W, H = config.VIRTUAL_W, config.VIRTUAL_H
        if not self.overlay:
            bg = g.assets.image("environments/backgrounds/ch1_alley_dusk.png", False); surf.blit(bg, (-30, 0))
        dim = pygame.Surface((W, H), pygame.SRCALPHA); dim.fill((8, 8, 20, 215 if self.overlay else 180)); surf.blit(dim, (0, 0))
        g.typo.draw(surf, "SETTINGS", (W // 2, 8), HEAD, config.YELLOW, align="center")
        draw_panel(surf, (56, 32, 372, 214), 120, (70, 76, 110))
        self.menu.draw(surf, g.typo, self.t)
        g.typo.draw(surf, "W/S select   A/D adjust   ENTER toggle   ESC back", (W // 2, H - 14), TINY, (130, 136, 170), align="center")
