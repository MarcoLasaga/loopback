"""Turns the supplied environment paintings into game backdrops.

Each source image is cropped (black letterbox removed where present), scaled to the
270px virtual height with a high quality filter, then palette-reduced so it sits with
the pixel-art sprites.  Output goes to assets/environments/backgrounds/.
"""
import os, sys
from PIL import Image
import numpy as np

SRC = sys.argv[1] if len(sys.argv) > 1 else "/mnt/user-data/uploads"
OUT = os.path.join(os.path.dirname(__file__), "..", "assets", "environments", "backgrounds")
H = 270
# name -> (source file stamp, crop box fraction or None, colours)
MAP = {
    "ch1_alley_dusk":   ("1796923019599", None, 72),
    "ch1_diner":        ("1796923121215", None, 72),
    "ch1_rooftop":      ("1796923467616", None, 72),
    "ch2_graffiti_day": ("1796923042152", None, 80),
    "ch2_graffiti_wall":("1796923436138", None, 80),
    "ch2_neon_alley":   ("1796923053526", None, 80),
    "ch3_subway_dark":  ("1796923023660", (0, 135, 1493, 500), 64),
    "ch3_subway_lit":   ("1796923190033", None, 64),
    "ch3_night_wall":   ("1796923390578", None, 64),
    "ch3_station_street":("1796923075625", None, 72),
    "ch4_bedroom":      ("1796923576602", None, 80),
}

def find(stamp):
    for f in os.listdir(SRC):
        if f.startswith(stamp):
            return os.path.join(SRC, f)
    raise FileNotFoundError(stamp)

os.makedirs(OUT, exist_ok=True)
for name, (stamp, box, ncol) in MAP.items():
    im = Image.open(find(stamp)).convert("RGB")
    if box:
        im = im.crop(box)
    w = round(im.width * H / im.height)
    im = im.resize((w, H), Image.LANCZOS)
    q = im.quantize(colors=ncol, method=Image.MEDIANCUT, dither=Image.Dither.NONE).convert("RGB")
    q.save(os.path.join(OUT, name + ".png"), optimize=True)
    print(name, q.size)
