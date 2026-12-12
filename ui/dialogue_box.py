import math
import pygame
from game import config
from .typography import BODY, SMALL, HEAD
from .menu_components import draw_panel

NAME_COLORS = {"NICO": (130, 210, 130), "JUNO": config.YELLOW, "MIKA": config.PINK, "P": (120, 170, 250), "RAE": (200, 150, 250), "TONTON": (250, 180, 120)}
PORTRAIT = {"NICO": ("protagonist", "protagonist"), "JUNO": ("npcs", "kite"), "MIKA": ("npcs", "mika"), "P": ("npcs", "paolo"), "RAE": ("npcs", "rae"), "TONTON": ("npcs", "tonton")}


class DialogueBox:
    def __init__(self, assets, typo):
        self.assets, self.typo = assets, typo

    def draw(self, surf, dlg, t):
        line = dlg.line
        if not line: return
        W, H = config.VIRTUAL_W, config.VIRTUAL_H
        box = pygame.Rect(20, H - 82, W - 40, 70)
        draw_panel(surf, box, 235, NAME_COLORS.get(line["who"], config.OFFWHITE))
        who = line["who"]; col = NAME_COLORS.get(who, config.OFFWHITE)
        px = box.x + 8
        if who in PORTRAIT:
            folder, nm = PORTRAIT[who]
            sheet = self.assets.sheet(folder, nm)
            fr = sheet["r"]["idle"][int(t * 4) % 5]
            head = fr.subsurface((0, 0, fr.get_width(), 30))
            pw = pygame.Rect(box.x + 8, box.y + 8, 36, 54)
            pygame.draw.rect(surf, (24, 26, 44), pw); pygame.draw.rect(surf, col, pw, 1)
            surf.blit(head, (pw.x + (pw.w - head.get_width()) // 2, pw.y + 6))
            px = pw.right + 8
        tag = pygame.Rect(px, box.y - 7, self.typo.width(who, BODY) + 12, 13)
        pygame.draw.rect(surf, col, tag); pygame.draw.rect(surf, config.INK, tag, 1)
        self.typo.draw(surf, who, (tag.x + 6, tag.y + 1), BODY, config.INK, shadow=None)
        n = len(dlg.visible_text())
        y = box.y + 10
        for ln in self.typo.wrap(line["text"], BODY, box.right - px - 12):
            if n > 0:
                self.typo.draw(surf, ln[:n], (px, y), BODY, config.OFFWHITE)
            n -= len(ln) + 1
            y += 12
        if dlg.chars >= len(line["text"]) and int(t * 3) % 2 == 0:
            pygame.draw.polygon(surf, col, [(box.right - 14, box.bottom - 12), (box.right - 8, box.bottom - 12), (box.right - 11, box.bottom - 7)])
