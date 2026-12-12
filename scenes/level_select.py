import pygame
from game import config
from game.scene_manager import Scene
from ui.menu_components import draw_panel
from ui.typography import BODY, SMALL, HEAD, TINY
from game.level_manager import load_level_data


class LevelSelectScene(Scene):
    def __init__(self, game):
        super().__init__(game)
        self.sel = min(game.save.data["current"], config.TOTAL_LEVELS) - 1
        self.names = {}
        for i in range(1, config.TOTAL_LEVELS + 1):
            try: self.names[i] = load_level_data(i)["name"]
            except Exception: self.names[i] = f"Level {i}"
        self.t = 0.0

    def enter(self): self.game.audio.music("menu")

    def handle_event(self, ev):
        g = self.game
        if ev.type == pygame.KEYDOWN:
            if ev.key == pygame.K_ESCAPE: g.audio.play("ui_select"); g.scenes.pop(); return
            r, c = divmod(self.sel, 5)
            if ev.key in (pygame.K_LEFT, pygame.K_a): c = (c - 1) % 5
            elif ev.key in (pygame.K_RIGHT, pygame.K_d): c = (c + 1) % 5
            elif ev.key in (pygame.K_UP, pygame.K_w): r = (r - 1) % 4
            elif ev.key in (pygame.K_DOWN, pygame.K_s): r = (r + 1) % 4
            elif ev.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_e): self.launch(self.sel + 1); return
            else: return
            self.sel = r * 5 + c; g.audio.play("ui_move")
        elif ev.type == pygame.MOUSEMOTION:
            i = self.cell_at(g.to_virtual(ev.pos))
            if i is not None and i != self.sel: self.sel = i; g.audio.play("ui_move")
        elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            i = self.cell_at(g.to_virtual(ev.pos))
            if i is not None: self.sel = i; self.launch(i + 1)

    def cell_rect(self, i):
        r, c = divmod(i, 5)
        return pygame.Rect(40 + c * 82, 62 + r * 42, 76, 38)

    def cell_at(self, p):
        for i in range(config.TOTAL_LEVELS):
            if self.cell_rect(i).collidepoint(p): return i
        return None

    def launch(self, lid):
        g = self.game
        if not g.save.is_unlocked(lid):
            g.audio.play("error"); return
        from .gameplay import GameplayScene
        g.audio.play("ui_select")
        g.change_scene(lambda: GameplayScene(g, lid, chapter_card=False))

    def update(self, dt): self.t += dt

    def draw(self, surf):
        g = self.game; W, H = config.VIRTUAL_W, config.VIRTUAL_H
        bg = g.assets.image("environments/backgrounds/ch2_neon_alley.png", False)
        surf.blit(bg, (-60, 0)); shade = pygame.Surface((W, H), pygame.SRCALPHA); shade.fill((8, 8, 20, 190)); surf.blit(shade, (0, 0))
        g.typo.draw(surf, "LEVEL SELECT", (W // 2, 8), HEAD, config.YELLOW, align="center")
        for ch, info in config.CHAPTERS.items():
            r = ch - 1
            g.typo.draw(surf, f"{ch}. {info['name']}", (40, 52 + r * 42), TINY, config.CYAN if g.save.chapter_unlocked(ch) else (90, 92, 110))
        for i in range(config.TOTAL_LEVELS):
            lid = i + 1; rc = self.cell_rect(i); r = rc.move(0, 8)
            unlocked = g.save.is_unlocked(lid); done = lid in g.save.data["completed"]; sel = i == self.sel
            col = config.YELLOW if sel else ((120, 130, 170) if unlocked else (60, 62, 80))
            r = pygame.Rect(rc.x, rc.y + 4, rc.w, rc.h - 8)
            draw_panel(surf, r, 215 if unlocked else 150, col)
            g.typo.draw(surf, f"{lid:02d}", (r.x + 5, r.y + 3), HEAD, col if unlocked else (90, 92, 110))
            if done: pygame.draw.polygon(surf, config.CYAN, [(r.right - 14, r.y + 8), (r.right - 11, r.y + 12), (r.right - 5, r.y + 4), (r.right - 11, r.y + 8)])
            if not unlocked:
                pygame.draw.rect(surf, (90, 92, 110), (r.right - 15, r.y + 9, 9, 7)); pygame.draw.arc(surf, (90, 92, 110), (r.right - 14, r.y + 3, 7, 8), 0, 3.14, 1)
        lid = self.sel + 1
        draw_panel(surf, (40, 240, W - 80, 22), 210, (70, 76, 110))
        nm = self.names.get(lid, "?") if g.save.is_unlocked(lid) else "LOCKED - finish the previous level"
        g.typo.draw(surf, f"{lid:02d}  {nm.upper()}", (48, 245), BODY, config.OFFWHITE)
        best = g.save.data["best"].get(str(lid))
        if best: g.typo.draw(surf, f"best {best['time']}s  echoes {best['echoes']}", (W - 48, 246), SMALL, config.CYAN, align="right")
        g.typo.draw(surf, "ESC back   ENTER play", (W // 2, H - 10), TINY, (120, 126, 160), align="center")
