"""Loads and caches every image / font / sprite sheet. Nothing is loaded inside the game loop
more than once: all lookups are memoised."""
import os, json
import numpy as np
import pygame
from . import config

OUTLINE_CYAN = (110, 245, 255)


class AssetManager:
    def __init__(self):
        self._img = {}; self._fonts = {}; self._text = {}; self._sheets = {}; self._plat = {}; self._bg = {}
        self.missing = set()

    # ---------------------------------------------------------------- images
    def path(self, *parts):
        return os.path.join(config.ASSET_DIR, *parts)

    def image(self, rel, alpha=True):
        key = (rel, alpha)
        if key not in self._img:
            p = self.path(*rel.split("/"))
            try:
                im = pygame.image.load(p)
                im = im.convert_alpha() if alpha else im.convert()
            except (pygame.error, FileNotFoundError):
                self.missing.add(rel)
                im = pygame.Surface((16, 16), pygame.SRCALPHA); im.fill((255, 0, 255, 255))
            self._img[key] = im
        return self._img[key]

    def flipped(self, rel):
        key = (rel, "flip")
        if key not in self._img:
            self._img[key] = pygame.transform.flip(self.image(rel), True, False)
        return self._img[key]

    def tinted(self, surf_key, surf, color, alpha=255):
        key = (surf_key, "tint", color, alpha)
        if key not in self._img:
            t = surf.copy(); t.fill(color + (255,), special_flags=pygame.BLEND_RGBA_MULT)
            t.set_alpha(alpha); self._img[key] = t
        return self._img[key]

    def faded(self, rel, alpha=110, gray=True):
        key = (rel, "faded", alpha, gray)
        if key not in self._img:
            s = self.image(rel).copy()
            if gray:
                arr = pygame.surfarray.pixels3d(s)
                g = (arr[..., 0] * 0.3 + arr[..., 1] * 0.5 + arr[..., 2] * 0.2).astype(np.uint8)
                arr[..., 0] = g * 0.6 + 40; arr[..., 1] = g * 0.65 + 46; arr[..., 2] = g * 0.8 + 70
                del arr
            s.set_alpha(alpha); self._img[key] = s
        return self._img[key]

    # ---------------------------------------------------------------- sprites
    def sheet(self, folder, name):
        key = (folder, name)
        if key in self._sheets: return self._sheets[key]
        base = self.path("characters", folder, f"{name}_sheet")
        img = pygame.image.load(base + ".png").convert_alpha()
        meta = json.load(open(base + ".json"))
        fw, fh = meta["frame_w"], meta["frame_h"]
        anims = {}
        for an, frs in meta["animations"].items():
            lst = []
            for f in frs:
                r = pygame.Surface((fw, fh), pygame.SRCALPHA)
                r.blit(img, (0, 0), (f["col"] * fw, f["row"] * fh, fw, fh))
                lst.append(r)
            anims[an] = lst
        flipped = {an: [pygame.transform.flip(s, True, False) for s in lst] for an, lst in anims.items()}
        echo = {an: [self._echo_version(s) for s in lst] for an, lst in anims.items()}
        echo_f = {an: [pygame.transform.flip(s, True, False) for s in lst] for an, lst in echo.items()}
        out = {"w": fw, "h": fh, "r": anims, "l": flipped, "echo_r": echo, "echo_l": echo_f}
        self._sheets[key] = out
        return out

    @staticmethod
    def _echo_version(surf):
        """Cyan hologram: luminance mapped to blue-cyan, plus a bright 1px rim."""
        w, h = surf.get_size()
        rgb = pygame.surfarray.array3d(surf).astype(np.float32)
        a = pygame.surfarray.array_alpha(surf) > 0
        lum = (rgb[..., 0] * .3 + rgb[..., 1] * .59 + rgb[..., 2] * .11) / 255.0
        out = np.zeros((w, h, 3), np.float32)
        out[..., 0] = 20 + lum * 70; out[..., 1] = 90 + lum * 150; out[..., 2] = 140 + lum * 115
        grown = a.copy()
        grown[1:, :] |= a[:-1, :]; grown[:-1, :] |= a[1:, :]; grown[:, 1:] |= a[:, :-1]; grown[:, :-1] |= a[:, 1:]
        rim = grown & ~a
        # also rim on the inside edge for readability on dark backdrops
        inner = a.copy(); inner[1:-1, 1:-1] &= ~(a[:-2, 1:-1] & a[2:, 1:-1] & a[1:-1, :-2] & a[1:-1, 2:])
        res = pygame.Surface((w + 2, h + 2), pygame.SRCALPHA)
        px = pygame.surfarray.pixels3d(res); al = pygame.surfarray.pixels_alpha(res)
        px[1:-1, 1:-1][a] = out[a].astype(np.uint8)
        px[1:-1, 1:-1][inner] = (OUTLINE_CYAN)
        al[1:-1, 1:-1][a] = 200
        del px, al
        # rim drawn outside
        big = pygame.Surface((w, h), pygame.SRCALPHA)
        px = pygame.surfarray.pixels3d(big); al = pygame.surfarray.pixels_alpha(big)
        px[a] = out[a].astype(np.uint8); px[inner] = OUTLINE_CYAN; al[a] = 205; al[rim] = 255; px[rim] = (40, 200, 240)
        del px, al
        return big

    # ---------------------------------------------------------------- fonts / text
    def font(self, file, size):
        key = (file, size)
        if key not in self._fonts:
            self._fonts[key] = pygame.font.Font(self.path("fonts", file), size)
        return self._fonts[key]

    def text(self, fontkey, string, color, shadow=None):
        key = (fontkey, string, color, shadow)
        s = self._text.get(key)
        if s is None:
            f = self.font(*fontkey)
            main = f.render(string, False, color)
            if shadow:
                sh = f.render(string, False, shadow)
                s = pygame.Surface((main.get_width() + 1, main.get_height() + 1), pygame.SRCALPHA)
                s.blit(sh, (1, 1)); s.blit(main, (0, 0))
            else:
                s = main
            if len(self._text) > 1500: self._text.clear()
            self._text[key] = s
        return s

    # ---------------------------------------------------------------- level art
    def platform_surface(self, w, h, style):
        key = (w, h, style)
        if key in self._plat: return self._plat[key]
        tile = self.image(f"environments/tiles/{style}.png", False)
        top = self.image(f"environments/tiles/{style}_top.png")
        s = pygame.Surface((w, h), pygame.SRCALPHA)
        for yy in range(0, h, 16):
            for xx in range(0, w, 16):
                s.blit(tile, (xx, yy))
        # depth darkening toward the bottom for tall blocks
        if h > 24:
            shade = pygame.Surface((w, h), pygame.SRCALPHA)
            for yy in range(h):
                a = min(110, int(yy / max(h, 1) * 150))
                shade.fill((8, 8, 18, a), (0, yy, w, 1))
            s.blit(shade, (0, 0))
        for xx in range(0, w, 16):
            s.blit(top, (xx, 0), (0, 0, min(16, w - xx), 4))
        pygame.draw.rect(s, config.INK, (0, 0, w, h), 1)
        self._plat[key] = s
        return s

    def background(self, name, level_w, tone):
        """Backdrop surface with soft-faded top (so sky/skyline layers show through), tinted by tone."""
        key = (name, level_w, tone)
        if key in self._bg: return self._bg[key]
        src = self.image(f"environments/backgrounds/{name}.png", False)
        need = int(config.VIRTUAL_W + max(0, level_w - config.VIRTUAL_W) * 0.35) + 4
        w = src.get_width()
        if w < need:
            tiles = (need // w) + 1
            big = pygame.Surface((w * tiles, src.get_height()))
            flip = pygame.transform.flip(src, True, False)
            for i in range(tiles):
                big.blit(src if i % 2 == 0 else flip, (i * w, 0))
            src = big
        s = src.convert_alpha() if src.get_flags() & pygame.SRCALPHA else src.copy().convert_alpha()
        s.fill(tone + (255,), special_flags=pygame.BLEND_RGBA_MULT)
        fade_h = 70
        al = pygame.surfarray.pixels_alpha(s)
        for y in range(fade_h):
            al[:, y] = int(255 * (y / fade_h) ** 1.2)
        del al
        self._bg[key] = s
        return s

    def graffiti(self, name):
        return self.image(f"graffiti/{name}.png")

    def object(self, name):
        return self.image(f"objects/{name}.png")
