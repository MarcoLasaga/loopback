import math
import pygame
from game import config
from .typography import BODY, SMALL, HEAD, TINY
from .menu_components import draw_panel, key_name


class HUD:
    def __init__(self, assets, typo, bindings):
        self.assets, self.typo, self.bindings = assets, typo, bindings

    def keys(self, text):
        b = self.bindings
        rep = {"{left}": key_name(b["left"]), "{right}": key_name(b["right"]), "{jump}": key_name(b["jump"]), "{interact}": key_name(b["interact"]),
               "{record}": key_name(b["record"]), "{remove}": key_name(b["remove"]), "{reset}": key_name(b["reset"])}
        for k, v in rep.items(): text = text.replace(k, v)
        return text

    def draw(self, surf, room, t, cam):
        lv, p = room.level, room.player
        W, H = config.VIRTUAL_W, config.VIRTUAL_H
        ch = config.CHAPTERS[lv.chapter]
        # --- top-left: chapter / level / objective
        draw_panel(surf, (6, 6, 190, 38), 190, (60, 66, 100))
        self.typo.draw(surf, f"CH {lv.chapter} - {ch['name']}", (12, 9), TINY, config.CYAN)
        self.typo.draw(surf, f"{lv.id:02d}  {lv.name.upper()}", (12, 18), BODY, config.YELLOW)
        self.typo.draw(surf, lv.objective, (12, 31), TINY, (190, 196, 220))
        # --- top-right: echoes
        n, mx = room.echo_sys.count, room.echo_sys.max
        draw_panel(surf, (W - 118, 6, 112, 24), 190, (60, 66, 100))
        self.typo.draw(surf, "ECHOES", (W - 112, 9), TINY, (160, 170, 210))
        for i in range(mx):
            cx = W - 62 + i * 16; cy = 22
            col = config.CYAN if i < n else (50, 60, 90)
            pygame.draw.polygon(surf, config.INK, [(cx, cy - 7), (cx + 7, cy), (cx, cy + 7), (cx - 7, cy)])
            pygame.draw.polygon(surf, col, [(cx, cy - 5), (cx + 5, cy), (cx, cy + 5), (cx - 5, cy)])
            if i < n: pygame.draw.polygon(surf, (220, 255, 255), [(cx, cy - 2), (cx + 2, cy), (cx, cy + 2), (cx - 2, cy)])
        self.typo.draw(surf, f"{n}/{mx}", (W - 112, 18), SMALL, config.OFFWHITE)
        # --- recording indicator
        if room.rec.active:
            pulse = int(t * 3) % 2 == 0
            pygame.draw.rect(surf, (200, 40, 60), (0, 0, W, H), 2)
            draw_panel(surf, (W // 2 - 56, 8, 112, 18), 220, (220, 50, 70))
            pygame.draw.circle(surf, (240, 60, 70) if pulse else (120, 30, 40), (W // 2 - 44, 17), 4)
            s = room.rec.seconds
            self.typo.draw(surf, f"REC {int(s // 60):02d}:{int(s % 60):02d}", (W // 2 - 34, 12), BODY, config.OFFWHITE)
            self.typo.draw(surf, f"[{key_name(self.bindings['record'])}] make Echo", (W // 2, 28), TINY, (255, 190, 200), align="center")
        # --- interaction prompt
        tgt = room.target
        if tgt is not None and not room.player.input_locked:
            lab = {"switch": "pull lever", "eswitch": "press panel", "note": "inspect", "graffiti": "look closer"}.get(tgt.kind, "use")
            x = int(p.cx - cam[0]); y = int(p.y - cam[1]) - 14
            txt = f"[{key_name(self.bindings['interact'])}] {lab}"
            w = self.typo.width(txt, SMALL) + 8
            draw_panel(surf, (x - w // 2, y - 10, w, 12), 230, config.YELLOW)
            self.typo.draw(surf, txt, (x, y - 9), SMALL, config.YELLOW, align="center")
        # --- tips
        tip = lv.tip_for(p.cx)
        if tip and not room.rec.active:
            tip = self.keys(tip)
            w = self.typo.width(tip, BODY) + 16
            draw_panel(surf, (W // 2 - w // 2, H - 26, w, 16), 200, (90, 96, 140))
            self.typo.draw(surf, tip, (W // 2, H - 24), BODY, (220, 224, 240), align="center")
        # --- messages
        y = 52
        for text, ttl in room.messages:
            w = self.typo.width(text, BODY) + 16
            draw_panel(surf, (W // 2 - w // 2, y, w, 16), 230, config.PINK)
            self.typo.draw(surf, text, (W // 2, y + 3), BODY, config.OFFWHITE, align="center"); y += 19
