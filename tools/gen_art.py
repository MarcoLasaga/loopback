"""Procedural pixel-art generator for LOOPBACK (tiles, props, graffiti, UI).

Everything is drawn at 4x and box-downsampled with palette posterising so that the
output matches the chunky look of the processed protagonist sprites.
Run:  python tools/gen_art.py
"""
import os, random, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps, ImageChops

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
A = os.path.join(ROOT, "assets")
FONTS = os.path.join(A, "fonts")
for d in ("environments/tiles", "objects", "graffiti", "ui", "effects"):
    os.makedirs(os.path.join(A, d), exist_ok=True)


def font(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name), size)


def save(img, rel):
    img.save(os.path.join(A, rel))


def chunk(img, f=4, bits=5):
    """Downscale by f, hard-edge alpha, posterise."""
    w, h = max(1, img.width // f), max(1, img.height // f)
    s = img.resize((w, h), Image.BOX)
    arr = np.array(s)
    a = arr[..., 3] > 110
    arr[..., 3] = np.where(a, 255, 0)
    rgb = Image.fromarray(arr[..., :3]).convert("RGB")
    rgb = ImageOps.posterize(rgb, bits)
    arr[..., :3] = np.array(rgb)
    arr[~a] = 0
    return Image.fromarray(arr, "RGBA")


def outline(img, col=(14, 12, 22, 255), n=1):
    arr = np.array(img)
    for _ in range(n):
        h, w = arr.shape[:2]
        out = np.zeros((h + 2, w + 2, 4), np.uint8); out[1:-1, 1:-1] = arr
        op = out[..., 3] > 0
        g = op.copy(); g[1:, :] |= op[:-1, :]; g[:-1, :] |= op[1:, :]; g[:, 1:] |= op[:, :-1]; g[:, :-1] |= op[:, 1:]
        out[g & ~op] = col; arr = out
    return Image.fromarray(arr, "RGBA")


# ---------------------------------------------------------------- tiles
def noise_tile(base, var, seed, size=16):
    rnd = random.Random(seed)
    im = Image.new("RGBA", (size, size), base + (255,))
    px = im.load()
    for y in range(size):
        for x in range(size):
            v = rnd.randint(-var, var)
            px[x, y] = tuple(max(0, min(255, c + v)) for c in base) + (255,)
    return im


def make_tiles():
    rnd = random.Random(7)
    # concrete
    t = noise_tile((88, 92, 102), 7, 1); d = ImageDraw.Draw(t)
    for _ in range(3):
        x, y = rnd.randint(0, 15), rnd.randint(0, 15)
        for i in range(rnd.randint(3, 6)):
            x = (x + rnd.choice((-1, 0, 1))) % 16; y = (y + 1) % 16; d.point((x, y), (60, 62, 72, 255))
    save(t, "environments/tiles/concrete.png")
    # brick
    t = Image.new("RGBA", (16, 16), (58, 50, 54, 255)); d = ImageDraw.Draw(t)
    for row in range(4):
        off = 0 if row % 2 == 0 else 4
        for bx in range(-1, 3):
            x0 = bx * 8 + off
            c = (122 + rnd.randint(-14, 14), 62 + rnd.randint(-8, 8), 52 + rnd.randint(-8, 8))
            d.rectangle([x0, row * 4, x0 + 6, row * 4 + 2], fill=c + (255,))
    save(t, "environments/tiles/brick.png")
    # metal
    t = noise_tile((66, 78, 94), 4, 3); d = ImageDraw.Draw(t)
    d.line([(0, 0), (15, 0)], (44, 52, 66, 255)); d.line([(0, 8), (15, 8)], (44, 52, 66, 255))
    for p in ((1, 1), (14, 1), (1, 9), (14, 9)):
        d.point(p, (130, 140, 156, 255))
    d.line([(5, 9), (6, 15)], (120, 70, 46, 255))
    save(t, "environments/tiles/metal.png")
    # subway tile
    t = Image.new("RGBA", (16, 16), (150, 156, 156, 255)); d = ImageDraw.Draw(t)
    for ty in range(2):
        for tx in range(2):
            c = 196 + rnd.randint(-6, 4)
            d.rectangle([tx * 8, ty * 8, tx * 8 + 6, ty * 8 + 6], fill=(c, c + 2, c, 255))
    save(t, "environments/tiles/tile.png")
    # wood
    t = noise_tile((104, 74, 50), 6, 5); d = ImageDraw.Draw(t)
    for y in (0, 5, 10):
        d.line([(0, y), (15, y)], (62, 42, 30, 255))
    save(t, "environments/tiles/wood.png")
    # roof
    t = noise_tile((52, 50, 66), 6, 9); d = ImageDraw.Draw(t)
    for _ in range(10):
        d.point((rnd.randint(0, 15), rnd.randint(0, 15)), (96, 94, 112, 255))
    save(t, "environments/tiles/roof.png")
    # top strips
    tops = {"concrete": (150, 154, 164), "brick": (160, 96, 80), "metal": (120, 140, 160), "tile": (230, 232, 226),
            "wood": (150, 110, 74), "roof": (92, 90, 120)}
    for k, c in tops.items():
        t = Image.new("RGBA", (16, 4), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
        d.line([(0, 0), (15, 0)], c + (255,)); d.line([(0, 1), (15, 1)], tuple(int(v * .75) for v in c) + (255,))
        d.line([(0, 2), (15, 2)], tuple(int(v * .5) for v in c) + (255,))
        for x in range(0, 16, 5):
            d.point((x + rnd.randint(0, 2), 3), tuple(int(v * .4) for v in c) + (255,))
        save(t, f"environments/tiles/{k}_top.png")


# ---------------------------------------------------------------- objects
def S(img, w, h):
    return img.resize((w, h), Image.NEAREST)


def make_objects():
    # pressure plate: base + button (up / down)
    for state, hh in (("up", 4), ("down", 2)):
        im = Image.new("RGBA", (24, 5), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rectangle([0, 3, 23, 4], fill=(40, 44, 58, 255))
        d.rectangle([2, 5 - 2 - hh + 2, 21, 2 if state == "up" else 3], fill=(224, 168, 64, 255) if state == "up" else (96, 224, 224, 255))
        d.line([(2, 1 if state == "up" else 2), (21, 1 if state == "up" else 2)], (255, 226, 140, 255) if state == "up" else (190, 255, 255, 255))
        save(im, f"objects/plate_{state}.png")
    # physical switch (lever box) off/on
    for st in ("off", "on"):
        im = Image.new("RGBA", (12, 16), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rectangle([1, 4, 10, 15], fill=(72, 74, 86, 255), outline=(18, 16, 26, 255))
        d.rectangle([3, 6, 8, 9], fill=(30, 30, 40, 255))
        if st == "off":
            d.line([(5, 8), (3, 3)], (220, 90, 70, 255), width=1); d.rectangle([2, 1, 4, 3], fill=(230, 70, 60, 255))
        else:
            d.line([(6, 8), (8, 3)], (120, 230, 120, 255), width=1); d.rectangle([7, 1, 9, 3], fill=(110, 240, 120, 255))
        d.rectangle([4, 12, 7, 13], fill=(224, 168, 64, 255) if st == "off" else (110, 240, 120, 255))
        save(im, f"objects/switch_{st}.png")
    # echo switch (cyan panel) off/on
    for st in ("off", "on"):
        im = Image.new("RGBA", (14, 18), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rectangle([0, 0, 13, 17], fill=(26, 38, 58, 255), outline=(14, 12, 22, 255))
        col = (70, 230, 255, 255) if st == "on" else (36, 90, 120, 255)
        d.ellipse([2, 3, 11, 12], outline=col, width=1)
        d.ellipse([5, 6, 8, 9], fill=col)
        d.rectangle([4, 14, 9, 15], fill=col)
        save(im, f"objects/eswitch_{st}.png")
    # door / gate tile 16x16 (vertical hazard-striped)
    im = Image.new("RGBA", (16, 16), (54, 58, 72, 255)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 15, 15], outline=(18, 16, 26, 255))
    for y in range(0, 16, 4):
        d.line([(1, y + 2), (14, y + 2)], (96, 102, 120, 255))
    d.rectangle([6, 0, 9, 15], fill=(40, 44, 56, 255))
    save(im, "objects/door.png")
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for x in (1, 6, 11):
        d.rectangle([x, 0, x + 2, 15], fill=(120, 126, 144, 255), outline=(18, 16, 26, 255))
    save(im, "objects/gate.png")
    # bridge (appearing platform)
    im = Image.new("RGBA", (16, 8), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 15, 5], fill=(40, 90, 110, 255), outline=(70, 230, 255, 255))
    d.line([(2, 3), (13, 3)], (150, 250, 255, 255))
    save(im, "objects/bridge.png")
    # elevator
    im = Image.new("RGBA", (32, 8), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 31, 7], fill=(86, 92, 108, 255), outline=(18, 16, 26, 255))
    for x in range(2, 30, 6):
        d.polygon([(x, 6), (x + 3, 6), (x + 5, 1), (x + 2, 1)], fill=(224, 168, 64, 255))
    save(im, "objects/elevator.png")
    # hazards: electric (2 frames) 16x16
    for i in range(2):
        im = Image.new("RGBA", (16, 16), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rectangle([0, 12, 15, 15], fill=(50, 54, 66, 255), outline=(18, 16, 26, 255))
        pts = [(1, 12)]
        rnd = random.Random(i * 13 + 2); x = 1
        while x < 15:
            x += rnd.randint(2, 4); pts.append((min(x, 15), rnd.randint(2, 10)))
        d.line(pts, (255, 238, 120, 255), width=1)
        d.line([(p[0], p[1] + 1) for p in pts], (80, 220, 255, 255), width=1)
        save(im, f"objects/spark_{i}.png")
    # train-yard spikes (rail spikes)
    im = Image.new("RGBA", (16, 10), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for x in (0, 8):
        d.polygon([(x, 9), (x + 3, 0), (x + 7, 9)], fill=(150, 90, 70, 255), outline=(18, 16, 26, 255))
    save(im, "objects/spikes.png")
    # exit door
    for st in ("closed", "open"):
        im = Image.new("RGBA", (24, 34), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rectangle([0, 0, 23, 33], fill=(36, 40, 54, 255), outline=(18, 16, 26, 255))
        d.rectangle([3, 4, 20, 33], fill=(20, 22, 32, 255) if st == "closed" else (232, 190, 96, 255))
        d.polygon([(8, 14), (16, 14), (16, 10), (22, 17), (16, 24), (16, 20), (8, 20)], fill=(70, 230, 255, 255)) if False else None
        d.polygon([(9, 17), (14, 12), (14, 15), (18, 15), (18, 19), (14, 19), (14, 22)], fill=(70, 230, 255, 255) if st == "open" else (60, 64, 80, 255))
        save(im, f"objects/exit_{st}.png")
    # collectibles 12x12
    def coll(name, fn):
        im = Image.new("RGBA", (12, 12), (0, 0, 0, 0)); d = ImageDraw.Draw(im); fn(d)
        save(outline(im), f"objects/coll_{name}.png")
    coll("photo", lambda d: (d.rectangle([1, 1, 10, 10], fill=(236, 228, 208, 255)), d.rectangle([2, 2, 9, 7], fill=(96, 120, 150, 255)), d.ellipse([4, 3, 6, 5], fill=(240, 200, 90, 255))))
    coll("note", lambda d: (d.rectangle([1, 1, 10, 10], fill=(238, 224, 150, 255)), [d.line([(2, y), (9, y)], (120, 100, 60, 255)) for y in (3, 5, 7)]))
    coll("sticker", lambda d: (d.ellipse([1, 1, 10, 10], fill=(240, 90, 160, 255)), d.polygon([(5, 2), (6, 5), (9, 5), (7, 7), (8, 9), (5, 8), (3, 9), (4, 7), (2, 5), (5, 5)], fill=(255, 240, 150, 255))))
    coll("fragment", lambda d: (d.polygon([(1, 3), (8, 1), (11, 6), (6, 11), (2, 9)], fill=(70, 230, 255, 255)), d.line([(3, 4), (8, 4)], (230, 255, 255, 255))))
    coll("item", lambda d: (d.rectangle([2, 4, 9, 10], fill=(224, 168, 64, 255)), d.rectangle([4, 1, 7, 4], fill=(170, 170, 184, 255))))
    # props
    def prop(name, w, h, fn):
        im = Image.new("RGBA", (w * 4, h * 4), (0, 0, 0, 0)); d = ImageDraw.Draw(im); fn(d, 4)
        save(outline(chunk(im, 4, 5)), f"objects/prop_{name}.png")
    def bench(d, k):
        d.rectangle([0, 8 * k, 28 * k, 11 * k], fill=(110, 76, 52, 255)); d.rectangle([0, 3 * k, 28 * k, 6 * k], fill=(128, 90, 60, 255))
        for x in (2, 25): d.rectangle([x * k, 11 * k, (x + 2) * k, 15 * k], fill=(50, 52, 64, 255))
    prop("bench", 30, 16, bench)
    def vending(d, k):
        d.rectangle([0, 0, 17 * k, 31 * k], fill=(200, 60, 60, 255)); d.rectangle([2 * k, 3 * k, 11 * k, 19 * k], fill=(60, 120, 160, 255))
        d.rectangle([13 * k, 5 * k, 15 * k, 12 * k], fill=(240, 220, 120, 255)); d.rectangle([3 * k, 24 * k, 14 * k, 27 * k], fill=(30, 20, 30, 255))
        for y in (6, 11, 16): d.line([(3 * k, y * k), (10 * k, y * k)], (230, 230, 240, 255), width=k)
    prop("vending", 18, 32, vending)
    def lamp(d, k):
        d.rectangle([5 * k, 6 * k, 6 * k, 47 * k], fill=(50, 54, 66, 255)); d.rectangle([5 * k, 4 * k, 14 * k, 6 * k], fill=(50, 54, 66, 255))
        d.rectangle([11 * k, 6 * k, 15 * k, 8 * k], fill=(255, 220, 140, 255))
    prop("lamp", 18, 48, lamp)
    def bin_(d, k):
        d.rectangle([1 * k, 4 * k, 13 * k, 17 * k], fill=(70, 96, 76, 255)); d.rectangle([0, 2 * k, 14 * k, 4 * k], fill=(54, 76, 60, 255))
        d.line([(3 * k, 7 * k), (3 * k, 15 * k)], (110, 140, 112, 255), width=k)
    prop("bin", 15, 18, bin_)
    def crate(d, k):
        d.rectangle([0, 0, 15 * k, 15 * k], fill=(120, 84, 52, 255)); d.rectangle([0, 0, 15 * k, 15 * k], outline=(70, 48, 32, 255), width=k)
        d.line([(0, 0), (15 * k, 15 * k)], (70, 48, 32, 255), width=k)
    prop("crate", 16, 16, crate)
    def poster(d, k):
        d.rectangle([0, 0, 13 * k, 19 * k], fill=(230, 220, 196, 255)); d.rectangle([2 * k, 2 * k, 11 * k, 9 * k], fill=(190, 70, 80, 255))
        for y in (12, 14, 16): d.line([(2 * k, y * k), (11 * k, y * k)], (90, 80, 70, 255), width=k)
    prop("poster", 14, 20, poster)
    def hoop(d, k):
        d.rectangle([14 * k, 0, 15 * k, 47 * k], fill=(60, 64, 78, 255)); d.rectangle([0, 6 * k, 15 * k, 20 * k], fill=(214, 214, 224, 255), outline=(60, 64, 78, 255), width=k)
        d.rectangle([4 * k, 11 * k, 10 * k, 17 * k], outline=(220, 80, 60, 255), width=k); d.rectangle([2 * k, 21 * k, 12 * k, 22 * k], fill=(240, 120, 50, 255))
    prop("hoop", 16, 48, hoop)
    def pole(d, k):
        d.rectangle([4 * k, 0, 6 * k, 63 * k], fill=(54, 48, 52, 255)); d.rectangle([0, 6 * k, 10 * k, 8 * k], fill=(54, 48, 52, 255)); d.rectangle([1 * k, 12 * k, 9 * k, 14 * k], fill=(54, 48, 52, 255))
    prop("pole", 11, 64, pole)
    def ac(d, k):
        d.rectangle([0, 0, 17 * k, 11 * k], fill=(150, 154, 164, 255)); d.ellipse([3 * k, 1 * k, 14 * k, 10 * k], fill=(60, 64, 76, 255)); d.line([(8 * k, 2 * k), (8 * k, 9 * k)], (150, 154, 164, 255), width=k)
    prop("ac", 18, 12, ac)
    def clock(d, k):
        d.ellipse([0, 0, 17 * k, 17 * k], fill=(230, 226, 210, 255), outline=(30, 28, 38, 255), width=k)
        d.line([(9 * k, 9 * k), (9 * k, 3 * k)], (30, 28, 38, 255), width=k); d.line([(9 * k, 9 * k), (13 * k, 11 * k)], (200, 60, 60, 255), width=k)
    prop("clock", 18, 18, clock)
    # effects
    im = Image.new("RGBA", (8, 8), (0, 0, 0, 0)); ImageDraw.Draw(im).ellipse([1, 1, 6, 6], fill=(120, 240, 255, 255)); save(im, "effects/spark.png")


# ---------------------------------------------------------------- graffiti
BUB = "ArchivoBlack-Regular.ttf"
TALL = "Anton-Regular.ttf"
HAND = "ComicRelief-Bold.ttf"


def bubble(text, fill, line, shadow, hl=(255, 255, 255), size=110, fnt=BUB, shear=0.18, tracking=0, f=4, extra_w=0, drips=True, seed=1):
    ft = font(fnt, size)
    tmp = ImageDraw.Draw(Image.new("L", (10, 10)))
    bb = tmp.textbbox((0, 0), text, font=ft, stroke_width=10)
    w, h = bb[2] - bb[0] + 60 + extra_w, bb[3] - bb[1] + 60
    base = Image.new("L", (w, h), 0)
    ImageDraw.Draw(base).text((30 - bb[0], 24 - bb[1]), text, font=ft, fill=255, stroke_width=0)
    mask = base
    # slant
    m = shear
    mask = mask.transform(mask.size, Image.AFFINE, (1, m, -m * h * 0.5, 0, 1, 0), Image.BICUBIC)
    thick = mask.filter(ImageFilter.MaxFilter(9))          # outline body
    thicker = mask.filter(ImageFilter.MaxFilter(15))
    out = Image.new("RGBA", (w + 30, h + 30), (0, 0, 0, 0))
    def paste(m_, col, off=(0, 0)):
        layer = Image.new("RGBA", m_.size, col)
        out.paste(layer, (15 + off[0], 15 + off[1]), m_)
    paste(thicker, shadow + (255,), (10, 10))
    paste(thicker, line + (255,))
    paste(mask, fill + (255,))
    # highlight: top-left inner stripe
    hlm = ImageChops.subtract(mask, ImageChops.offset(mask, 6, 8))
    paste(hlm.filter(ImageFilter.MaxFilter(3)), hl + (255,))
    if drips:
        rnd = random.Random(seed); d = ImageDraw.Draw(out)
        arr = np.array(mask)
        for x in range(30, arr.shape[1] - 30, 38):
            ys = np.nonzero(arr[:, x] > 128)[0]
            if len(ys) and rnd.random() < .6:
                y0 = ys.max() + 15; L = rnd.randint(12, 34)
                d.rectangle([x + 12, y0, x + 18, y0 + L], fill=fill + (255,)); d.ellipse([x + 11, y0 + L - 4, x + 19, y0 + L + 4], fill=fill + (255,))
    return out.crop(out.getbbox())


def kite_symbol(size=128, col=(250, 224, 60), line=(14, 12, 22), loop=(70, 230, 255)):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    s = size
    body = [(s * .50, s * .02), (s * .78, s * .30), (s * .50, s * .62), (s * .22, s * .30)]
    d.polygon(body, fill=col + (255,), outline=line + (255,), width=s // 22)
    d.line([(s * .50, s * .02), (s * .50, s * .62)], fill=line + (255,), width=s // 30)
    d.line([(s * .22, s * .30), (s * .78, s * .30)], fill=line + (255,), width=s // 30)
    # looping tail: string with a loop back to the kite ("loopback")
    pts = []
    for i in range(0, 61):
        t = i / 60 * 2 * math.pi
        pts.append((s * .50 + math.sin(t) * s * .20 + (i / 60) * s * .06, s * .80 + (math.cos(t) * s * .10) - (i / 60) * s * .04 * 0))
    d.line([(s * .50, s * .62), (s * .46, s * .72)], fill=line + (255,), width=s // 26)
    d.ellipse([s * .30, s * .70, s * .70, s * .98], outline=loop + (255,), width=s // 16)
    d.ellipse([s * .30 - 3, s * .70 - 3, s * .70 + 3, s * .98 + 3], outline=line + (255,), width=3)
    return im


def make_graffiti():
    G = lambda im, rel, fac=4, bits=5: save(chunk(im, fac, bits), rel)
    save_ = lambda im, rel: G(im, rel)
    # personal tag
    k = kite_symbol(); G(k.resize((256, 256), Image.LANCZOS), "graffiti/tag_kite.png", 8)
    G(k.resize((192, 192), Image.LANCZOS), "graffiti/tag_kite_small.png", 12)
    # KITE wildstyle-ish piece
    G(bubble("KITE", (250, 224, 60), (176, 36, 44), (20, 16, 30), size=120, seed=2), "graffiti/piece_kite.png", 5)
    G(bubble("LOWLINE", (240, 120, 190), (92, 50, 160), (20, 16, 30), hl=(255, 230, 250), size=100, seed=3), "graffiti/piece_lowline.png", 5)
    G(bubble("COME BACK", (240, 240, 232), (30, 30, 44), (200, 50, 60), hl=(160, 230, 255), size=90, fnt=TALL, seed=4), "graffiti/msg_comeback.png", 5)
    G(bubble("NOT YET", (70, 230, 255), (20, 40, 80), (14, 12, 22), hl=(230, 255, 255), size=100, fnt=TALL, seed=5), "graffiti/msg_notyet.png", 5)
    G(bubble("I SEE YOU", (250, 150, 60), (120, 40, 30), (14, 12, 22), hl=(255, 240, 200), size=90, fnt=TALL, seed=6), "graffiti/msg_iseeyou.png", 5)
    G(bubble("11:47", (255, 90, 90), (40, 12, 28), (14, 12, 22), hl=(255, 220, 200), size=130, fnt=TALL, seed=7), "graffiti/msg_1147.png", 5)
    G(bubble("DON'T LOOK AWAY", (200, 200, 214), (40, 40, 60), (14, 12, 22), size=80, fnt=TALL, seed=8, shear=0.1), "graffiti/msg_dontlookaway.png", 5)
    G(bubble("THREE OF US", (70, 230, 255), (20, 50, 90), (14, 12, 22), hl=(235, 255, 255), size=100, fnt=TALL, seed=9), "graffiti/msg_threeofus.png", 5)
    G(bubble("YOU'RE LATE", (240, 240, 150), (60, 50, 30), (14, 12, 22), size=90, fnt=TALL, seed=10, shear=0.12), "graffiti/msg_late.png", 5)
    G(bubble("STILL HERE", (170, 130, 240), (50, 30, 100), (14, 12, 22), hl=(235, 220, 255), size=100, fnt=TALL, seed=11), "graffiti/msg_stillhere.png", 5)
    G(bubble("I'M BACK", (250, 224, 60), (14, 12, 22), (70, 230, 255), hl=(255, 255, 255), size=110, seed=12), "graffiti/msg_imback.png", 5)
    G(bubble("SKATE OR LEAVE", (240, 110, 80), (60, 20, 30), (14, 12, 22), size=80, fnt=TALL, seed=13), "graffiti/old_skate.png", 5)
    G(bubble("RAE + P", (240, 140, 190), (80, 40, 90), (14, 12, 22), size=90, fnt=HAND, seed=14, shear=0.05, drips=False), "graffiti/old_rae.png", 5)
    # loop symbol
    im = Image.new("RGBA", (256, 256), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([20, 20, 236, 236], outline=(70, 230, 255, 255), width=18)
    d.polygon([(190, 20), (236, 70), (150, 70)], fill=(70, 230, 255, 255))
    d.ellipse([110, 110, 146, 146], fill=(250, 224, 60, 255))
    G(im, "graffiti/loop_symbol.png", 8)
    # three shadows mural: person + 3 shadows (plain) and revealed
    def three(reveal):
        W, H = 520, 300
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle([0, 0, W - 1, H - 1], radius=16, fill=(40, 46, 72, 255) if not reveal else (24, 40, 70, 255))
        for i in range(5):
            d.rectangle([0, 220 + i * 14, W, 232 + i * 14], fill=(34 + i * 3, 38 + i * 3, 60 + i * 3, 255))
        def person(cx, col, sc=1.0, alpha=255):
            hy = 90
            d.ellipse([cx - 22 * sc, hy - 22 * sc, cx + 22 * sc, hy + 22 * sc], fill=col + (alpha,))
            d.rounded_rectangle([cx - 28 * sc, hy + 26 * sc, cx + 28 * sc, hy + 120 * sc], radius=10, fill=col + (alpha,))
            d.rectangle([cx - 24 * sc, hy + 120 * sc, cx - 4 * sc, hy + 190 * sc], fill=col + (alpha,))
            d.rectangle([cx + 4 * sc, hy + 120 * sc, cx + 24 * sc, hy + 190 * sc], fill=col + (alpha,))
        person(W // 2, (250, 224, 60))
        for cx in (W // 2 - 150, W // 2 + 150, W // 2 + 300 if False else W // 2 - 270):
            pass
        shadow_col = (14, 12, 24) if not reveal else (70, 230, 255)
        for cx in (90, 175, 345 + 85):
            person(cx, shadow_col, 0.85)
        d.rounded_rectangle([0, 0, W - 1, H - 1], radius=16, outline=(14, 12, 22, 255), width=8)
        return im
    G(three(False), "graffiti/mural_three.png", 5)
    G(three(True), "graffiti/mural_three_rev.png", 5)
    # the last wall (big mural, incomplete / complete)
    def last(complete):
        W, H = 800, 320
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rectangle([0, 0, W, H], fill=(44, 40, 60, 255))
        for i in range(0, W, 40):
            d.rectangle([i, 0, i + 20, H], fill=(48, 44, 66, 255))
        # skyline
        rnd = random.Random(4)
        for x in range(0, W, 50):
            hh = rnd.randint(60, 150); d.rectangle([x, H - hh - 40, x + 44, H], fill=(28, 24, 44, 255))
            for wy in range(H - hh - 30, H - 50, 22):
                for wx in range(x + 6, x + 40, 14):
                    if rnd.random() < .55: d.rectangle([wx, wy, wx + 6, wy + 9], fill=(250, 214, 110, 255))
        kk = kite_symbol(220); im.alpha_composite(kk, (290, 20))
        # two figures
        def fig(cx, col, hat):
            d.ellipse([cx - 20, 150, cx + 20, 190], fill=col + (255,)); d.rounded_rectangle([cx - 30, 196, cx + 30, 280], radius=10, fill=col + (255,))
            d.rectangle([cx - 24, 280, cx - 4, 310], fill=col + (255,)); d.rectangle([cx + 4, 280, cx + 24, 310], fill=col + (255,))
            d.pieslice([cx - 24, 140, cx + 24, 188], 180, 360, fill=hat + (255,))
        fig(130, (250, 224, 60), (250, 224, 60))
        if complete:
            fig(670, (70, 140, 80), (40, 120, 60))
            d.line([(170, 240), (630, 240)], fill=(70, 230, 255, 255), width=10)
            d.ellipse([380, 214, 420, 254], fill=(250, 224, 60, 255))
        else:
            d.rectangle([640, 140, 700, 310], outline=(180, 180, 200, 255), width=4)
            d.line([(640, 310), (700, 140)], fill=(180, 180, 200, 255), width=3)
        d.rectangle([0, 0, W - 1, H - 1], outline=(14, 12, 22, 255), width=10)
        return im
    G(last(False), "graffiti/mural_last_open.png", 6)
    G(last(True), "graffiti/mural_last_done.png", 6)
    # layered old paint (under-layer visible when echo passes)
    G(bubble("RAE + P", (240, 140, 190), (80, 40, 90), (14, 12, 22), size=90, fnt=BUB, seed=15, shear=0.05), "graffiti/layer_old.png", 5)


# ---------------------------------------------------------------- UI
def make_ui():
    # panel: paper with tape (notes)
    W, H = 168, 104
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([2, 4, W - 3, H - 3], fill=(236, 226, 196, 255), outline=(18, 16, 26, 255))
    d.rectangle([4, 6, W - 5, H - 5], outline=(214, 200, 164, 255))
    d.rectangle([W // 2 - 14, 0, W // 2 + 14, 9], fill=(250, 224, 60, 200), outline=(180, 150, 30, 255))
    save(im, "ui/paper.png")
    # dialogue box frame
    W, H = 440, 64
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W - 1, H - 1], fill=(14, 14, 26, 232), outline=(250, 224, 60, 255))
    d.rectangle([2, 2, W - 3, H - 3], outline=(46, 50, 76, 255))
    save(im, "ui/dialogue.png")
    # logo
    lg = bubble("LOOPBACK", (250, 224, 60), (160, 30, 50), (14, 12, 22), hl=(255, 252, 230), size=150, seed=21, shear=0.14)
    save(chunk(lg, 5, 5), "ui/logo.png")
    # key caps
    im = Image.new("RGBA", (13, 13), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 12, 12], fill=(230, 230, 240, 255), outline=(18, 16, 26, 255)); d.rectangle([1, 10, 11, 11], fill=(150, 150, 170, 255))
    save(im, "ui/keycap.png")


if __name__ == "__main__":
    make_tiles(); make_objects(); make_graffiti(); make_ui()
    print("art generated")
