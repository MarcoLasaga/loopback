"""Keyboard + mouse driven menu list with buttons, sliders, toggles, choices and key-rebind rows."""
import pygame
from game import config
from .typography import BODY, SMALL, HEAD
from .menu_components import draw_triangle, key_name


class Item:
    def __init__(self, label, kind="button", action=None, get=None, set_=None, choices=None, step=0.1, enabled=True, section=False):
        self.label, self.kind, self.action = label, kind, action
        self.get, self.set, self.choices, self.step = get, set_, choices, step
        self.enabled = enabled; self.section = section


class Menu:
    def __init__(self, items, x, y, row_h=20, width=200, font=HEAD, visible=None, align="left"):
        self.items = items; self.x, self.y, self.row_h, self.w = x, y, row_h, width
        self.font = font; self.visible = visible or len(items); self.align = align
        self.sel = self._first(); self.scroll = 0
        self.rebinding = None          # Item currently waiting for a key press
        self.on_change = None

    def _first(self):
        for i, it in enumerate(self.items):
            if it.enabled and not it.section: return i
        return 0

    def _step(self, d):
        n = len(self.items)
        for _ in range(n):
            self.sel = (self.sel + d) % n
            it = self.items[self.sel]
            if it.enabled and not it.section: break
        if self.sel < self.scroll: self.scroll = self.sel
        if self.sel >= self.scroll + self.visible: self.scroll = self.sel - self.visible + 1
        if self.sel == 0 or (self.items[0].section and self.sel == 1): self.scroll = 0

    def rect_for(self, idx):
        return pygame.Rect(self.x - (self.w // 2 if self.align == "center" else 0), self.y + (idx - self.scroll) * self.row_h, self.w, self.row_h)

    def handle(self, ev, audio=None, to_virtual=None):
        if self.rebinding is not None:
            if ev.type == pygame.KEYDOWN:
                if ev.key != pygame.K_ESCAPE:
                    self.rebinding.set(pygame.key.name(ev.key))
                self.rebinding = None
                if audio: audio.play("ui_select")
                return True
            return True
        if ev.type == pygame.KEYDOWN:
            if ev.key in (pygame.K_DOWN, pygame.K_s):
                self._step(1); audio and audio.play("ui_move")
            elif ev.key in (pygame.K_UP, pygame.K_w):
                self._step(-1); audio and audio.play("ui_move")
            elif ev.key in (pygame.K_LEFT, pygame.K_a): self._adjust(-1, audio)
            elif ev.key in (pygame.K_RIGHT, pygame.K_d): self._adjust(1, audio)
            elif ev.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_e): self._activate(audio)
        elif ev.type == pygame.MOUSEMOTION and to_virtual:
            p = to_virtual(ev.pos)
            for i in range(self.scroll, min(len(self.items), self.scroll + self.visible)):
                it = self.items[i]
                if it.enabled and not it.section and self.rect_for(i).collidepoint(p):
                    if self.sel != i: self.sel = i; audio and audio.play("ui_move")
        elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1 and to_virtual:
            p = to_virtual(ev.pos)
            for i in range(self.scroll, min(len(self.items), self.scroll + self.visible)):
                it = self.items[i]
                if it.enabled and not it.section and self.rect_for(i).collidepoint(p):
                    self.sel = i
                    if it.kind in ("slider", "choice") and p[0] > self.rect_for(i).centerx: self._adjust(1, audio)
                    elif it.kind == "slider": self._adjust(-1, audio)
                    else: self._activate(audio)
        elif ev.type == pygame.MOUSEWHEEL:
            self._step(-ev.y)
        return False

    def _adjust(self, d, audio):
        it = self.items[self.sel]
        if it.kind == "slider":
            it.set(max(0.0, min(1.0, round(it.get() + d * it.step, 2)))); audio and audio.play("ui_move")
            if self.on_change: self.on_change(it)
        elif it.kind == "choice":
            idx = (it.choices.index(it.get()) + d) % len(it.choices) if it.get() in it.choices else 0
            it.set(it.choices[idx]); audio and audio.play("ui_move")
            if self.on_change: self.on_change(it)
        elif it.kind == "toggle":
            it.set(not it.get()); audio and audio.play("ui_move")
            if self.on_change: self.on_change(it)

    def _activate(self, audio):
        it = self.items[self.sel]
        if it.kind == "button":
            audio and audio.play("ui_select")
            if it.action: it.action()
        elif it.kind == "toggle":
            it.set(not it.get()); audio and audio.play("ui_select")
            if self.on_change: self.on_change(it)
        elif it.kind == "choice": self._adjust(1, audio)
        elif it.kind == "key":
            self.rebinding = it; audio and audio.play("ui_select")

    def draw(self, surf, typo, t):
        for i in range(self.scroll, min(len(self.items), self.scroll + self.visible)):
            it = self.items[i]; r = self.rect_for(i)
            selected = (i == self.sel) and not it.section
            if it.section:
                typo.draw(surf, it.label, (r.x, r.y + 6), SMALL, (120, 140, 180)); continue
            col = (config.YELLOW if selected else (config.OFFWHITE if it.enabled else (90, 92, 110)))
            if self.align == "center":
                typo.draw(surf, it.label, (r.centerx, r.y + 1), self.font, col, align="center")
                if selected:
                    wlab = typo.width(it.label, self.font)
                    draw_triangle(surf, r.centerx - wlab // 2 - 12, r.y + self.row_h // 2 - 1, col)
                    pygame.draw.rect(surf, config.CYAN, (r.centerx - wlab // 2, r.y + self.row_h - 2, wlab, 1))
                continue
            if selected: draw_triangle(surf, r.x - 10, r.y + self.row_h // 2, col)
            typo.draw(surf, it.label, (r.x, r.y + 1), self.font if self.font != HEAD else BODY, col)
            vx = r.right
            if it.kind == "slider":
                v = it.get(); bw = 70
                pygame.draw.rect(surf, (40, 44, 70), (vx - bw, r.y + 5, bw, 5)); pygame.draw.rect(surf, config.CYAN if selected else (90, 140, 170), (vx - bw, r.y + 5, int(bw * v), 5))
                pygame.draw.rect(surf, config.INK, (vx - bw, r.y + 5, bw, 5), 1)
                typo.draw(surf, f"{int(v * 100)}%", (vx - bw - 6, r.y + 1), SMALL, col, align="right")
            elif it.kind == "toggle":
                typo.draw(surf, "ON" if it.get() else "OFF", (vx, r.y + 1), BODY, config.CYAN if it.get() else (140, 120, 130), align="right")
            elif it.kind == "choice":
                typo.draw(surf, str(it.get()), (vx, r.y + 1), BODY, config.CYAN, align="right")
            elif it.kind == "key":
                txt = "PRESS A KEY..." if self.rebinding is it else key_name(it.get())
                typo.draw(surf, txt, (vx, r.y + 1), BODY, config.PINK if self.rebinding is it else config.CYAN, align="right")
        if len(self.items) > self.visible:
            x = self.x + self.w + 8
            top = self.y; hgt = self.visible * self.row_h
            pygame.draw.rect(surf, (40, 44, 70), (x, top, 3, hgt))
            hh = max(8, int(hgt * self.visible / len(self.items)))
            yy = top + int((hgt - hh) * self.scroll / max(1, len(self.items) - self.visible))
            pygame.draw.rect(surf, config.CYAN, (x, yy, 3, hh))
