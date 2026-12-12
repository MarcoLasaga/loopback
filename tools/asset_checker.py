"""Checks that every asset the code references exists (images, sfx, music, ambient, sprite sheets, fonts)."""
import os, re, sys, glob
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
A = os.path.join(ROOT, "assets")


def scan():
    missing = []
    src = ""
    for f in glob.glob(os.path.join(ROOT, "**", "*.py"), recursive=True):
        if os.sep + "tools" + os.sep in f or os.sep + "tests" + os.sep in f: continue
        src += open(f, encoding="utf-8").read() + "\n"
    for name in set(re.findall(r'play\("([a-z_0-9]+)"', src)):
        if not os.path.exists(os.path.join(A, "audio", "sfx", name + ".wav")): missing.append(f"sfx/{name}.wav")
    for name in set(re.findall(r'music\("([a-z_0-9]+)"', src)) | {"ch1", "ch2", "ch3", "ch4", "menu", "ending"}:
        if not os.path.exists(os.path.join(A, "audio", "music", name + ".wav")): missing.append(f"music/{name}.wav")
    for name in {"rain", "wind", "train", "hum", "drip"}:
        if not os.path.exists(os.path.join(A, "audio", "ambient", name + ".wav")): missing.append(f"ambient/{name}.wav")
    for name in set(re.findall(r'object\("([a-z_0-9]+)"\)', src)) | {"plate_up", "plate_down", "door", "gate", "bridge", "elevator", "exit_open", "exit_closed", "spark_0", "spark_1", "spikes",
                                                                      "switch_on", "switch_off", "eswitch_on", "eswitch_off"} | {f"coll_{k}" for k in ("photo", "note", "sticker", "fragment", "item")}:
        if not os.path.exists(os.path.join(A, "objects", name + ".png")): missing.append(f"objects/{name}.png")
    for p in ("bench", "vending", "lamp", "bin", "crate", "poster", "hoop", "pole", "ac", "clock"):
        if not os.path.exists(os.path.join(A, "objects", f"prop_{p}.png")): missing.append(f"objects/prop_{p}.png")
    for st in ("concrete", "brick", "metal", "tile", "wood", "roof"):
        for suffix in ("", "_top"):
            if not os.path.exists(os.path.join(A, "environments", "tiles", f"{st}{suffix}.png")): missing.append(f"tiles/{st}{suffix}.png")
    for who in ("protagonist/protagonist", "npcs/kite", "npcs/mika", "npcs/paolo", "npcs/rae", "npcs/tonton"):
        for ext in ("_sheet.png", "_sheet.json"):
            if not os.path.exists(os.path.join(A, "characters", who + ext)): missing.append(f"characters/{who}{ext}")
    for f in ("Anton-Regular.ttf", "ComicRelief-Bold.ttf", "ComicRelief-Regular.ttf", "DejaVuSans-Bold.ttf", "ArchivoBlack-Regular.ttf"):
        if not os.path.exists(os.path.join(A, "fonts", f)): missing.append("fonts/" + f)
    return sorted(set(missing))


if __name__ == "__main__":
    m = scan()
    for x in m: print("MISSING", x)
    print("asset check:", "FAILED" if m else "OK")
    sys.exit(1 if m else 0)
