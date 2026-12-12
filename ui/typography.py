"""Text helpers on top of AssetManager (pixel text, wrapping, alignment)."""
import pygame
from game import config

BODY = ("ComicRelief-Bold.ttf", 9)
SMALL = ("DejaVuSans-Bold.ttf", 8)
HEAD = ("Anton-Regular.ttf", 16)
BIG = ("Anton-Regular.ttf", 30)
NOTE = ("ComicRelief-Regular.ttf", 9)
TINY = ("DejaVuSans-Bold.ttf", 7)


class Typography:
    def __init__(self, assets):
        self.a = assets

    def draw(self, surf, text, pos, font=BODY, color=config.OFFWHITE, shadow=config.INK, align="left"):
        s = self.a.text(font, text, color, shadow)
        x, y = pos
        if align == "center": x -= s.get_width() // 2
        elif align == "right": x -= s.get_width()
        surf.blit(s, (int(x), int(y)))
        return s.get_width()

    def width(self, text, font=BODY):
        return self.a.font(*font).size(text)[0]

    def wrap(self, text, font, max_w):
        f = self.a.font(*font); lines = []
        for para in text.split("\n"):
            cur = ""
            for word in para.split(" "):
                t = (cur + " " + word).strip()
                if f.size(t)[0] <= max_w: cur = t
                else:
                    if cur: lines.append(cur)
                    cur = word
            lines.append(cur)
        return lines

    def line_h(self, font):
        return self.a.font(*font).get_linesize()
