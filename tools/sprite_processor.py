"""Sprite sheet processor for LOOPBACK.

Takes the supplied 4x5 character sheets (checkerboard "fake transparency"
backgrounds), removes the background by flood-filling from the outside through
neutral light-gray/white pixels (outlines stop the fill), detects leftover
enclosed checker pockets, splits the sheet into frames, drops speed-lines,
scales every frame by one common factor and aligns feet to a common baseline.

Usage:  python tools/sprite_processor.py <sheet.png> <out_dir> <name> [target_height]
"""
import sys, os, json
from collections import deque
import numpy as np
from PIL import Image

ROWS = 4
COLS = 5
ANIM_LAYOUT = {  # row -> animation name (sheet layout, verified by eye)
    0: "idle", 1: "walk", 2: "run", 3: "jump",
}
JUMP_NAMES = ["jump_start", "jump_rise", "jump_apex", "fall", "land"]


def neutral_light(a, vmin=185):
    r = a[..., 0].astype(int); g = a[..., 1].astype(int); b = a[..., 2].astype(int)
    mx = np.maximum(np.maximum(r, g), b); mn = np.minimum(np.minimum(r, g), b)
    return (mx - mn <= 10) & (mn >= vmin)


def flood_background(a):
    """Boolean mask of background pixels (checker + grey bands + ghost streaks)."""
    h, w, _ = a.shape
    cand = neutral_light(a, 185)
    # grey screenshot bands (128) are neutral but dark: treat as background too
    r = a[..., 0].astype(int); g = a[..., 1].astype(int); b = a[..., 2].astype(int)
    band = (np.abs(r - g) <= 4) & (np.abs(g - b) <= 4) & (r > 110) & (r < 150)
    cand = cand | band
    bg = np.zeros((h, w), bool)
    dq = deque()
    for x in range(w):
        for y in (0, h - 1):
            if cand[y, x] and not bg[y, x]:
                bg[y, x] = True; dq.append((y, x))
    for y in range(h):
        for x in (0, w - 1):
            if cand[y, x] and not bg[y, x]:
                bg[y, x] = True; dq.append((y, x))
    while dq:
        y, x = dq.popleft()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = y + dy, x + dx
            if 0 <= ny < h and 0 <= nx < w and cand[ny, nx] and not bg[ny, nx]:
                bg[ny, nx] = True; dq.append((ny, nx))
    return bg


def label(mask):
    """Simple 4-connected labelling. Returns (labels, n)."""
    h, w = mask.shape
    lab = np.zeros((h, w), np.int32); n = 0
    for sy in range(h):
        for sx in range(w):
            if mask[sy, sx] and lab[sy, sx] == 0:
                n += 1; lab[sy, sx] = n; dq = deque([(sy, sx)])
                while dq:
                    y, x = dq.popleft()
                    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        ny, nx = y + dy, x + dx
                        if 0 <= ny < h and 0 <= nx < w and mask[ny, nx] and lab[ny, nx] == 0:
                            lab[ny, nx] = n; dq.append((ny, nx))
    return lab, n


def remove_enclosed_checker(a, bg):
    """Remove checker pockets enclosed by the outline (between arm and body etc.)."""
    rest = neutral_light(a, 190) & ~bg
    lab, n = label(rest)
    out = bg.copy()
    for i in range(1, n + 1):
        m = lab == i
        cnt = int(m.sum())
        if cnt < 40:
            continue
        v = a[..., 0][m]
        white = (v >= 245).mean(); gray = ((v >= 192) & (v <= 212)).mean()
        # checker pockets contain both tones in quantity; eyes / soles are almost pure white
        if white > 0.2 and gray > 0.2:
            out |= m
    return out


def build_rgba(path):
    im = Image.open(path).convert("RGB")
    a = np.array(im)
    bg = flood_background(a)
    bg = remove_enclosed_checker(a, bg)
    alpha = (~bg).astype(np.uint8) * 255
    rgba = np.dstack([a, alpha])
    return rgba


def split_frames(rgba):
    alpha = rgba[..., 3] > 0
    lab, n = label(alpha)
    comps = []
    for i in range(1, n + 1):
        ys, xs = np.nonzero(lab == i)
        if len(ys) < 25:
            continue
        comps.append((i, len(ys), xs.min(), xs.max(), ys.min(), ys.max()))
    big = [c for c in comps if c[1] > 1500]
    return lab, comps, big


OUTLINE = (18, 16, 26, 255)


def drop_specks(arr, min_px):
    lab, n = label(arr[..., 3] > 0)
    for i in range(1, n + 1):
        m = lab == i
        if m.sum() < min_px:
            arr[m] = 0
    return arr


def add_outline(arr):
    """Pad by 1px and paint a 1px dark outline around the silhouette (keeps tiny sprites readable)."""
    h, w = arr.shape[:2]
    out = np.zeros((h + 2, w + 2, 4), np.uint8)
    out[1:-1, 1:-1] = arr
    op = out[..., 3] > 0
    grown = op.copy()
    grown[1:, :] |= op[:-1, :]; grown[:-1, :] |= op[1:, :]
    grown[:, 1:] |= op[:, :-1]; grown[:, :-1] |= op[:, 1:]
    edge = grown & ~op
    out[edge] = OUTLINE
    return out


def process(path, out_dir, name, target_h=44):
    os.makedirs(out_dir, exist_ok=True)
    rgba = build_rgba(path)
    lab, comps, big = split_frames(rgba)
    if len(big) != ROWS * COLS:
        print(f"[warn] {name}: expected {ROWS*COLS} frame bodies, found {len(big)}")
    # sort into rows by centre y then columns by centre x
    big.sort(key=lambda c: (c[4] + c[5]) / 2)
    rows = [sorted(big[r * COLS:(r + 1) * COLS], key=lambda c: c[2]) for r in range(ROWS)]
    frames = []
    for r, row in enumerate(rows):
        for c, comp in enumerate(row):
            i, area, x0, x1, y0, y1 = comp
            mask = lab == i
            # keep small parts that overlap the body bbox (hands, earbuds) but drop speed lines
            keep = mask.copy()
            for j, a2, bx0, bx1, by0, by1 in comps:
                if j == i or a2 < 25:
                    continue
                w_, h_ = bx1 - bx0 + 1, by1 - by0 + 1
                thin = (h_ <= 6 and w_ >= 12)
                inside = bx0 >= x0 - 4 and bx1 <= x1 + 4 and by0 >= y0 - 4 and by1 <= y1 + 4
                if inside and not thin:
                    keep |= lab == j
            ys, xs = np.nonzero(keep)
            bx0, bx1, by0, by1 = xs.min(), xs.max(), ys.min(), ys.max()
            crop = rgba[by0:by1 + 1, bx0:bx1 + 1].copy()
            crop[~keep[by0:by1 + 1, bx0:bx1 + 1]] = 0
            frames.append((r, c, crop))
    # one common scale: idle frame heights define the character height
    idle_h = np.median([f[2].shape[0] for f in frames if f[0] == 0])
    scale = target_h / idle_h
    scaled = []
    for r, c, crop in frames:
        im = Image.fromarray(crop, "RGBA")
        w, h = max(1, round(im.width * scale)), max(1, round(im.height * scale))
        # premultiply-ish resize to avoid grey halos
        im = im.resize((w, h), Image.LANCZOS)
        arr = np.array(im)
        arr[..., 3] = np.where(arr[..., 3] > 150, 255, 0)
        arr[arr[..., 3] == 0] = 0
        scaled.append((r, c, arr))
    maxw = max(f[2].shape[1] for f in scaled) + 4
    maxh = max(f[2].shape[0] for f in scaled) + 3
    FW, FH = maxw + (maxw % 2), maxh
    # global palette clean-up (pixel-art look): quantise opaque pixels to 32 colours
    allpx = np.concatenate([f[2][f[2][..., 3] > 0][:, :3] for f in scaled])
    pal_img = Image.fromarray(allpx.reshape(-1, 1, 3).astype(np.uint8)).quantize(colors=32, method=Image.MEDIANCUT)
    meta = {"frame_w": FW, "frame_h": FH, "animations": {}, "scale": scale}
    sheet = Image.new("RGBA", (FW * COLS, FH * ROWS), (0, 0, 0, 0))
    for r, c, arr in scaled:
        h, w = arr.shape[:2]
        op = arr[..., 3] > 0
        rgb = arr[..., :3].reshape(-1, 1, 3)
        q = Image.fromarray(rgb.astype(np.uint8)).quantize(palette=pal_img)
        qa = np.array(q.convert("RGB")).reshape(h, w, 3)
        arr2 = arr.copy(); arr2[..., :3] = qa; arr2[~op] = 0
        arr2 = drop_specks(arr2, 8)
        arr2 = add_outline(arr2)
        h, w = arr2.shape[:2]
        op = arr2[..., 3] > 0
        cx = np.nonzero(op)[1].mean()
        ox = int(round(FW / 2 - cx)); oy = FH - h
        tile = Image.fromarray(arr2, "RGBA")
        sheet.alpha_composite(tile, (c * FW + max(0, ox), r * FH + max(0, oy)))
    sheet.save(os.path.join(out_dir, f"{name}_sheet.png"))
    for r in range(ROWS):
        anim = ANIM_LAYOUT[r]
        if anim == "jump":
            for c, nm in enumerate(JUMP_NAMES):
                meta["animations"][nm] = [{"row": r, "col": c}]
        else:
            meta["animations"][anim] = [{"row": r, "col": c} for c in range(COLS)]
    json.dump(meta, open(os.path.join(out_dir, f"{name}_sheet.json"), "w"), indent=1)
    return meta


if __name__ == "__main__":
    src, out, nm = sys.argv[1:4]
    th = int(sys.argv[4]) if len(sys.argv) > 4 else 44
    m = process(src, out, nm, th)
    print(nm, m["frame_w"], m["frame_h"], "scale %.3f" % m["scale"])
