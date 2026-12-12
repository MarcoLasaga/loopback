"""Static validation of every level file + story references.
Run:  python tools/level_validator.py     (exit code 1 on any error)"""
import os, sys, json, glob
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from game import config

PLAN_OPS = {"to", "R", "wait", "e", "back"}
INPUT_KEYS = ("plates", "eswitches", "switches", "murals")


def validate_level(d, story=None):
    errs = []
    lid = d.get("id", "?")
    def err(msg): errs.append(f"L{lid}: {msg}")
    for k in ("id", "chapter", "name", "bg", "size", "spawn", "exit", "solids", "plan"):
        if k not in d: err(f"missing key '{k}'")
    if errs: return errs
    w, h = d["size"]
    # --- ids
    ids = []
    for key in INPUT_KEYS + ("doors", "bridges", "elevators", "hazards", "collectibles", "notes", "graffiti"):
        for o in d.get(key, []):
            if "id" not in o: err(f"{key} entry without id")
            else: ids.append(o["id"])
    dup = {i for i in ids if ids.count(i) > 1}
    if dup: err(f"duplicate ids {sorted(dup)}")
    signals = {o["id"] for k in INPUT_KEYS for o in d.get(k, [])}
    # --- references
    for key in ("doors", "bridges", "elevators"):
        for o in d.get(key, []):
            if not o.get("needs"): err(f"{key[:-1]} '{o['id']}' has no needs")
            for n in o.get("needs", []):
                if n not in signals: err(f"{key[:-1]} '{o['id']}' needs unknown signal '{n}'")
    for o in d.get("hazards", []):
        for n in o.get("off_when", []):
            if n not in signals: err(f"hazard '{o['id']}' off_when unknown '{n}'")
    for n in d["exit"].get("needs", []):
        if n not in signals: err(f"exit needs unknown signal '{n}'")
    for g in d.get("graffiti", []):
        for n in g.get("reveal", {}).get("ids", []):
            if n not in signals: err(f"graffiti '{g['id']}' reveal unknown '{n}'")
        if not os.path.exists(os.path.join(config.ASSET_DIR, "graffiti", g["art"] + ".png")): err(f"graffiti art '{g['art']}' missing")
        if g.get("under") and not os.path.exists(os.path.join(config.ASSET_DIR, "graffiti", g["under"] + ".png")): err(f"graffiti under-art '{g['under']}' missing")
    for m in d.get("murals", []):
        for a in (m["art"], m["art_rev"]):
            if not os.path.exists(os.path.join(config.ASSET_DIR, "graffiti", a + ".png")): err(f"mural art '{a}' missing")
        if len(m["zones"]) < 1: err(f"mural '{m['id']}' has no zones")
    if not os.path.exists(os.path.join(config.ASSET_DIR, "environments", "backgrounds", d["bg"] + ".png")): err(f"background '{d['bg']}' missing")
    # --- geometry sanity
    if not d["solids"]: err("no solids")
    for s in d["solids"]:
        if len(s) < 4 or s[2] <= 0 or s[3] <= 0: err(f"bad solid {s}")
        elif s[0] < -1 or s[0] + s[2] > w + 1: err(f"solid {s} outside level width {w}")
    def supported(x, y, tol=3):
        for s in d["solids"]:
            if s[0] - 6 <= x <= s[0] + s[2] + 6 and abs(s[1] - y) <= tol: return True
        for o in d.get("oneways", []):
            if o[0] <= x <= o[0] + o[2] and abs(o[1] - y) <= tol: return True
        for b in d.get("bridges", []):
            if b["x"] <= x <= b["x"] + b["w"] and abs(b["y"] - y) <= tol: return True
        return False
    sx, sy = d["spawn"]
    if not supported(sx, sy): err(f"spawn {d['spawn']} is not standing on a platform")
    ex, ey = d["exit"]["x"], d["exit"]["y"]
    if not supported(ex, ey): err(f"exit {(ex, ey)} is not standing on a platform")
    if not (0 <= ex <= w): err("exit outside level")
    for p in d.get("plates", []):
        if not supported(p["x"] + p["w"] / 2, p["y"]): err(f"plate '{p['id']}' floats (no surface at its y)")
    for o in d.get("eswitches", []) + d.get("switches", []):
        if not supported(o["x"] + 6, o["y"]): err(f"switch '{o['id']}' floats")
    for m in d.get("murals", []):
        for z in m["zones"]:
            if not supported(z[0] + z[2] / 2, z[1]): err(f"mural '{m['id']}' zone {z} floats")
    # --- plan
    mx = d.get("max_echoes", config.MAX_ECHOES); recording = False; made = 0; live = 0
    for tok in d["plan"]:
        if tok[0] not in PLAN_OPS: err(f"unknown plan op {tok}")
        if tok[0] == "R":
            if recording: made += 1; live += 1
            recording = not recording
            if recording and live >= mx: err("plan exceeds max_echoes")
        if tok[0] == "back": live -= 1
    if recording: err("plan leaves a recording open")
    if not any(t[0] == "to" and t[1] == "exit" for t in d["plan"]): err("plan never goes to the exit")
    # --- story refs
    if story:
        for key in ("intro", "outro"):
            if d.get(key) and d[key] not in story["dialogue"]: err(f"{key} dialogue '{d[key]}' missing")
        for t in d.get("triggers", []):
            if t["dialogue"] not in story["dialogue"]: err(f"trigger dialogue '{t['dialogue']}' missing")
        for c in d.get("collectibles", []):
            if c.get("lore") not in story["lore"]: err(f"collectible '{c['id']}' lore missing")
        for n in d.get("notes", []):
            if n.get("lore") not in story["lore"]: err(f"note '{n['id']}' lore missing")
        for g in d.get("graffiti", []):
            if g.get("lore") and g["lore"] not in story["lore"]: err(f"graffiti '{g['id']}' lore missing")
        for f in d.get("figures", []):
            if not os.path.exists(os.path.join(config.ASSET_DIR, "characters", "npcs", f["npc"] + "_sheet.png")): err(f"figure '{f['npc']}' sprite missing")
    return errs


def validate_all():
    errs = []
    files = sorted(glob.glob(os.path.join(config.LEVEL_DIR, "level_*.json")))
    if len(files) != config.TOTAL_LEVELS: errs.append(f"expected {config.TOTAL_LEVELS} level files, found {len(files)}")
    story = json.load(open(os.path.join(config.DATA_DIR, "story", "story.json"), encoding="utf-8"))
    seen = []
    for f in files:
        d = json.load(open(f, encoding="utf-8"))
        errs += validate_level(d, story); seen.append(d.get("id"))
        ch = [c for c, i in config.CHAPTERS.items() if d.get("id") in i["levels"]]
        if not ch or ch[0] != d.get("chapter"): errs.append(f"L{d.get('id')}: chapter mismatch")
    if sorted(seen) != list(range(1, config.TOTAL_LEVELS + 1)): errs.append("level ids are not 1..20")
    return errs


if __name__ == "__main__":
    e = validate_all()
    for x in e: print("ERROR", x)
    print("validation:", "FAILED" if e else "OK (20 levels)")
    sys.exit(1 if e else 0)
