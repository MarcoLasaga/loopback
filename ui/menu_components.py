"""Shared UI drawing: panels, tape, prompts, confirm dialog."""
import math
import pygame
from game import config
from .typography import BODY, SMALL, HEAD, BIG, NOTE, TINY

PAPER = (236, 226, 196)
PAPER_DARK = (214, 200, 164)
INK_TEXT = (40, 34, 30)


def draw_panel(surf, rect, alpha=205, border=config.YELLOW, fill=(12, 12, 24)):
    r = pygame.Rect(rect)
    s = pygame.Surface(r.size, pygame.SRCALPHA)
    s.fill(fill + (alpha,))
    surf.blit(s, r.topleft)
    pygame.draw.rect(surf, border, r, 1)
    pygame.draw.rect(surf, (46, 50, 76), r.inflate(-4, -4), 1)


def draw_triangle(surf, x, y, color=config.YELLOW, size=4):
    pygame.draw.polygon(surf, config.INK, [(x - 1, y - size - 1), (x - 1, y + size + 1), (x + size + 2, y)])
    pygame.draw.polygon(surf, color, [(x, y - size), (x, y + size), (x + size, y)])


def key_name(key):
    names = {"space": "SPACE", "backspace": "BKSP", "escape": "ESC", "return": "ENTER"}
    return names.get(key, key.upper())


def draw_paper(surf, typo, assets, rect, title, text, kind="note", t=0.0, footer="[E] close"):
    r = pygame.Rect(rect)
    sh = r.move(3, 3); pygame.draw.rect(surf, (6, 6, 14), sh)
    pygame.draw.rect(surf, PAPER, r)
    pygame.draw.rect(surf, PAPER_DARK, r.inflate(-6, -6), 1)
    pygame.draw.rect(surf, config.INK, r, 1)
    tape = pygame.Rect(r.centerx - 16, r.y - 5, 32, 10)
    pygame.draw.rect(surf, (250, 224, 60), tape); pygame.draw.rect(surf, (180, 150, 30), tape, 1)
    icon = assets.object("coll_" + {"photo": "photo", "note": "note", "sticker": "sticker", "fragment": "fragment", "item": "item"}.get(kind, "note")) \
        if kind in ("photo", "note", "sticker", "fragment", "item") else None
    x0 = r.x + 12
    if icon:
        big = pygame.transform.scale(icon, (24, 24)); surf.blit(big, (x0, r.y + 12)); x0 += 30
    elif kind == "graffiti":
        k = assets.graffiti("tag_kite_small"); surf.blit(k, (x0, r.y + 12)); x0 += k.get_width() + 6
    typo.draw(surf, title, (x0, r.y + 12), HEAD, INK_TEXT, shadow=None)
    pygame.draw.line(surf, (190, 170, 120), (r.x + 12, r.y + 36), (r.right - 12, r.y + 36))
    y = r.y + 44
    for line in typo.wrap(text, NOTE, r.w - 28):
        typo.draw(surf, line, (r.x + 14, y), NOTE, INK_TEXT, shadow=None); y += 11
    if footer and int(t * 2) % 2 == 0:
        typo.draw(surf, footer, (r.right - 12, r.bottom - 14), SMALL, (120, 100, 70), shadow=None, align="right")


class Toast:
    def __init__(self):
        self.items = []

    def add(self, text, sub=None, ttl=3.2, color=config.CYAN):
        self.items.append([text, sub, ttl, ttl, color])
        self.items = self.items[-3:]

    def update(self, dt):
        for i in self.items: i[2] -= dt
        self.items = [i for i in self.items if i[2] > 0]

    def draw(self, surf, typo):
        y = 52
        for text, sub, ttl, total, color in self.items:
            a = min(1.0, ttl / 0.4, (total - ttl) / 0.25 + 0.01)
            w = max(typo.width(text, BODY), typo.width(sub or "", SMALL)) + 16
            x = config.VIRTUAL_W - w - 6 + int((1 - min(1.0, a)) * 40)
            h = 24 if sub else 16
            draw_panel(surf, (x, y, w, h), 220, color)
            typo.draw(surf, text, (x + 8, y + 3), BODY, color)
            if sub: typo.draw(surf, sub, (x + 8, y + 14), SMALL, config.OFFWHITE)
            y += h + 4


class Confirm:
    """Small yes/no modal."""
    def __init__(self, text, on_yes, on_no=None):
        self.text, self.on_yes, self.on_no = text, on_yes, on_no
        self.sel = 1

    def handle(self, ev):
        if ev.type == pygame.KEYDOWN:
            if ev.key in (pygame.K_LEFT, pygame.K_a, pygame.K_RIGHT, pygame.K_d, pygame.K_TAB):
                self.sel = 1 - self.sel
            elif ev.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_e):
                return self._fire()
            elif ev.key in (pygame.K_y,):
                self.sel = 0; return self._fire()
            elif ev.key in (pygame.K_n, pygame.K_ESCAPE):
                self.sel = 1; return self._fire()
        return False

    def _fire(self):
        (self.on_yes if self.sel == 0 else (self.on_no or (lambda: None)))()
        return True

    def draw(self, surf, typo, t):
        W, H = config.VIRTUAL_W, config.VIRTUAL_H
        dim = pygame.Surface((W, H), pygame.SRCALPHA); dim.fill((0, 0, 0, 150)); surf.blit(dim, (0, 0))
        r = (W // 2 - 140, H // 2 - 40, 280, 80)
        draw_panel(surf, r, 240, config.PINK)
        y = r[1] + 12
        for line in typo.wrap(self.text, BODY, 260):
            typo.draw(surf, line, (W // 2, y), BODY, config.OFFWHITE, align="center"); y += 11
        for i, lab in enumerate(("YES", "NO")):
            x = W // 2 + (-50 if i == 0 else 50)
            col = config.YELLOW if i == self.sel else (140, 140, 160)
            typo.draw(surf, lab, (x, r[1] + 56), HEAD, col, align="center")
            if i == self.sel: draw_triangle(surf, x - 30, r[1] + 64, col)
