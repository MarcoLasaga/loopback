import math
import pygame
from game import config


class Note:
    """Readable object (poster, bench, vending machine...). Player only."""
    kind = "note"
    def __init__(self, d):
        self.id = d["id"]; self.x, self.y = d["x"], d["y"]; self.prop = d.get("prop"); self.lore = d.get("lore", self.id)
        self.seen = False
        self.w, self.h = 18, 24
        if self.prop: self._img = None
    @property
    def rect(self): return (self.x - 10, self.y - 26, 20, 26)
    def draw(self, surf, cam, assets, t):
        if self.prop:
            img = assets.object("prop_" + self.prop)
            surf.blit(img, (self.x - img.get_width() // 2 - cam[0], self.y - img.get_height() - cam[1]))
        else:
            r = pygame.Rect(self.x - 4 - cam[0], self.y - 10 - cam[1], 8, 8)
            if int(t * 2) % 2 == 0 and not self.seen:
                surf.fill((250, 224, 60), (r.x + 3, r.y - 4, 2, 2))


class Prop:
    kind = "prop"
    def __init__(self, d):
        self.prop = d["kind"]; self.x, self.y = d["x"], d["y"]; self.front = d.get("front", False)
        self.glow = self.prop in ("lamp",)
    def draw(self, surf, cam, assets, t):
        img = assets.object("prop_" + self.prop)
        surf.blit(img, (self.x - img.get_width() // 2 - cam[0], self.y - img.get_height() - cam[1]))


class GraffitiPiece:
    """Graffiti with gameplay meaning. reveal: always | echo_near | player_near | needs | interact.
    Optional `under` layer is the older paint that shows through when revealed."""
    kind = "graffiti"
    def __init__(self, d):
        self.id = d["id"]; self.x, self.y = d["x"], d["y"]; self.art = d["art"]; self.under = d.get("under")
        self.reveal = d.get("reveal", {"type": "always"}); self.lore = d.get("lore")
        self.popup = d.get("popup", False)
        self.revealed = self.reveal.get("type") == "always"; self.discovered = False; self.fade = 1.0 if self.revealed else 0.0
        self.faded_alpha = d.get("faded", 70)
    def size(self, assets):
        return assets.graffiti(self.art).get_size()
    @property
    def rect_wh(self):
        return None
    def center(self, assets):
        w, h = self.size(assets); return (self.x + w / 2, self.y + h / 2)
    def draw(self, surf, cam, assets, t):
        self.fade += ((1.0 if self.revealed else 0.0) - self.fade) * 0.12
        pos = (self.x - cam[0], self.y - cam[1])
        if self.under and self.fade > 0.3:
            under = assets.graffiti(self.under)
            surf.blit(under, pos)
            return
        if self.reveal.get("type") == "always":
            surf.blit(assets.graffiti(self.art), pos); return
        # hidden: faint traces; revealed: full colour with a shimmer
        if self.fade > 0.5:
            surf.blit(assets.graffiti(self.art), pos)
            if int(t * 6) % 12 == 0:
                w, h = self.size(assets); surf.fill((220, 255, 255), (pos[0] + int(t * 40) % max(1, w), pos[1], 1, h), special_flags=pygame.BLEND_RGB_ADD)
        else:
            surf.blit(assets.faded(f"graffiti/{self.art}.png", self.faded_alpha, True), pos)


class Trigger:
    kind = "trigger"
    def __init__(self, d, idx):
        self.id = d.get("id", f"trg{idx}"); self.rect = (d["x"], d["y"], d["w"], d["h"]); self.dialogue = d["dialogue"]
        self.once = d.get("once", True); self.fired = False


class ExitDoor:
    kind = "exit"
    def __init__(self, d):
        self.x, self.y = d["x"], d["y"]; self.needs = d.get("needs", []); self.open = not self.needs
        self.w, self.h = 24, 34
    @property
    def rect(self): return (self.x - 12, self.y - 34, 24, 34)
    def draw(self, surf, cam, assets, t):
        img = assets.object("exit_open" if self.open else "exit_closed")
        surf.blit(img, (self.x - 12 - cam[0], self.y - 34 - cam[1]))
        if self.open:
            a = 0.5 + 0.5 * math.sin(t * 4)
            surf.fill((int(60 * a), int(40 * a), int(10 * a)), (self.x - 12 - cam[0], self.y - 34 - cam[1], 24, 34), special_flags=pygame.BLEND_RGB_ADD)
