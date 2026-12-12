"""Automated solvability checker.

Plans routes through each level's platforms by SIMULATING jumps with the real physics, then drives the real
Room (same code as the game) with synthetic key presses to play the level's authored `plan`.

Plan tokens (level["plan"]):
  ["to", "plate:p1" | "switch:s1" | "eswitch:e1" | "zone:m1:0" | "coll:c1" | "exit" | "pos:x:y"]
  ["R"]            press the record key (start / stop recording)
  ["wait", frames]
  ["e"]            press interact
  ["back"]         remove latest echo (BACKSPACE)
Usage: python tools/solver_bot.py [level ids...]
"""
import os, sys, json, glob
from collections import deque
os.environ.setdefault("SDL_VIDEODRIVER", "dummy"); os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import pygame
from game import config
from game.collision import move_body
from game.input_manager import Inputs
from entities.entity import Body

H = config.PLAYER_H


class Seg:
    def __init__(self, x0, x1, y, kind, elev=None):
        self.x0, self.x1, self.y, self.kind, self.elev = x0, x1, y, kind, elev
        self.edges = []
    def contains(self, cx):
        return self.x0 - 12.5 <= cx <= self.x1 + 12.5
    def __repr__(self):
        return f"Seg({self.kind},{self.x0:.0f}-{self.x1:.0f}@{self.y})"


def build_segments(data):
    solids = [tuple(s[:4]) for s in data.get("solids", [])]
    raw = [(s[0], s[0] + s[2], s[1], "solid") for s in solids]
    raw += [(o[0], o[0] + o[2], o[1], "oneway") for o in data.get("oneways", [])]
    raw += [(b["x"], b["x"] + b["w"], b["y"], "bridge") for b in data.get("bridges", [])]
    haz = [(h["x"], h["y"], h["w"], h["h"]) for h in data.get("hazards", []) if not h.get("off_when")]
    segs = []
    for x0, x1, y, kind in raw:
        ranges = [(x0, x1)]
        for (sx, sy, sw, sh) in solids:
            if sy < y and sy + sh > y - H and sx < x1 and sx + sw > x0:     # something solid in the standing column
                new = []
                for a, b in ranges:
                    if sx + sw <= a or sx >= b: new.append((a, b)); continue
                    if sx > a: new.append((a, sx - 7))
                    if sx + sw < b: new.append((sx + sw + 7, b))
                ranges = new
        for (hx, hy, hw, hh) in haz:                 # always-on hazards cut walkable ground
            if hy + hh >= y - 2 and hy < y + 2:
                new = []
                for a, b in ranges:
                    if hx + hw <= a or hx >= b: new.append((a, b)); continue
                    if hx > a: new.append((a, hx - 8))
                    if hx + hw < b: new.append((hx + hw + 8, b))
                ranges = new
        for a, b in ranges:
            if b - a >= 4: segs.append(Seg(a + 6 if kind != "solid" or True else a, b - 6, y, kind))
    for e in data.get("elevators", []):
        w = e.get("w", 32)
        segs.append(Seg(e["x"] + 8, e["x"] + w - 8, e["y0"], "elev_dn", e["id"]))
        segs.append(Seg(e["x"] + 8, e["x"] + w - 8, e["y1"], "elev_up", e["id"]))
    return segs


def make_colliders(data):
    sol = [tuple(s[:4]) for s in data.get("solids", [])]
    sol += [(b["x"], b["y"], b["w"], 8) for b in data.get("bridges", [])]   # assume bridges powered
    ow = [(o[0], o[1], o[2], 6) for o in data.get("oneways", [])]
    return sol, ow


def seg_at(segs, cx, bottom, tol=2.5):
    best = None
    for s in segs:
        if abs(s.y - bottom) <= tol and s.contains(cx):
            return s
    return best


def simulate(data, segs, sol, ow, seg, cx, direction, jump):
    b = Body(cx - config.PLAYER_W / 2, seg.y - H, config.PLAYER_W, H)
    b.vx = direction * config.MAX_SPEED; b.on_ground = True
    dt = config.FIXED_DT
    if jump:
        b.vy = config.JUMP_VELOCITY
    airborne = bool(jump); left_ground = bool(jump)
    for i in range(240):
        if direction:
            b.vx = direction * config.MAX_SPEED
        g = config.GRAVITY * (config.FALL_GRAVITY_MULT if b.vy > 0 else 1.0)
        b.vy = min(b.vy + g * dt, config.MAX_FALL)
        move_body(b, sol, ow, dt)
        if not b.on_ground: left_ground = True
        if left_ground and b.on_ground and i > 2:
            land = seg_at(segs, b.x + b.w / 2, b.y + b.h)
            cx = b.x + b.w / 2
            if land is not None and not (land.x0 <= cx <= land.x1):
                return (None, 0)            # only accept landings with a safe margin (>= 6px of platform under the feet)
            return (land, cx) if land else (None, 0)
        if b.y > 600: return (None, 0)
    return (None, 0)


def build_graph(data, segs):
    sol, ow = make_colliders(data)
    for s in segs:
        if s.kind == "elev_dn":
            up = [t for t in segs if t.elev == s.elev and t.kind == "elev_up"][0]
            s.edges.append(("ride", up, (s.x0 + s.x1) / 2, 0, (up.x0 + up.x1) / 2))
        xs = set()
        for off in (0, 4, 10, 18, 28, 40, 60):
            xs.add(s.x0 + off); xs.add(s.x1 - off)
        step = 24
        xx = s.x0
        while xx < s.x1:
            xs.add(xx); xx += step
        xs = sorted(x for x in xs if s.x0 <= x <= s.x1)
        for d in (-1, 1):
            for x in xs:
                near_edge = (d == 1 and s.x1 - x < 70) or (d == -1 and x - s.x0 < 70)
                if not near_edge and not (s.kind == "elev_dn"): pass
                land, lx = simulate(data, segs, sol, ow, s, x, d, True)
                if land is not None and land is not s:
                    s.edges.append(("jump", land, x, d, lx))
                land, lx = simulate(data, segs, sol, ow, s, x, d, False) if (x == (s.x1 if d == 1 else s.x0)) else (None, 0)
                if land is not None and land is not s:
                    s.edges.append(("drop", land, x, d, lx))
        for t in segs:                       # walking between touching segments at the same height
            if t is not s and abs(t.y - s.y) <= 1 and (abs(t.x0 - s.x1) <= 18 or abs(s.x0 - t.x1) <= 18):
                if t.kind.startswith("elev") != s.kind.startswith("elev") or True:
                    d = 1 if t.x0 >= s.x1 - 18 else -1
                    s.edges.append(("walk", t, s.x1 if d == 1 else s.x0, d, t.x0 + 2 if d == 1 else t.x1 - 2))


def find_path(segs, start, goal):
    q = deque([start]); prev = {start: None}
    while q:
        s = q.popleft()
        if s is goal: break
        for e in sorted(s.edges, key=lambda e: {"walk": 0, "drop": 1, "ride": 2, "jump": 3}[e[0]]):
            t = e[1]
            if t not in prev:
                prev[t] = (s, e); q.append(t)
    if goal not in prev: return None
    path = []; cur = goal
    while prev[cur]:
        s, e = prev[cur]; path.append((s, e)); cur = s
    return list(reversed(path))


class Bot:
    def __init__(self, data, assets=None, verbose=False):
        from game.room import Room
        from game.asset_manager import AssetManager
        self.data = data
        self.assets = assets or AssetManager()
        self.room = Room(data, self.assets)
        self.segs = build_segments(data); build_graph(data, self.segs)
        self.verbose = verbose
        self.steps = 0; self.max_steps = 60 * 400; self.events = []
        self.carry = Inputs()

    # ---- primitive: advance one step with given held keys
    def tick(self, left=False, right=False, jump_held=False, jump_pressed=False, interact=False, record=False, remove=False):
        if self.steps > self.max_steps: raise RuntimeError("step budget exceeded")
        inp = Inputs(left=left, right=right, jump_held=jump_held, jump_pressed=jump_pressed, interact=interact, record=record, remove=remove)
        ev = self.room.step(inp); self.steps += 1
        self.events += ev
        return ev

    @property
    def p(self):
        return self.room.player

    def cur_seg(self):
        return seg_at(self.segs, self.p.cx, self.p.y + self.p.h, 3.0)

    # ---- targets
    def resolve(self, ref):
        lv = self.room.level
        kind, *rest = ref.split(":")
        if kind == "plate":
            o = [x for x in lv.plates if x.id == rest[0]][0]; return (o.x + o.w / 2, o.y)
        if kind in ("switch", "eswitch"):
            o = [x for x in (lv.switches if kind == "switch" else lv.eswitches) if x.id == rest[0]][0]; return (o.x + o.w / 2, o.y + o.h)
        if kind == "zone":
            m = [x for x in lv.murals if x.id == rest[0]][0]; zx, zy, zw = m.zones[int(rest[1])]; return (zx + zw / 2, zy)
        if kind == "coll":
            o = [x for x in lv.collectibles if x.id == rest[0]][0]; return (o.x, o.y)
        if kind == "note":
            o = [x for x in lv.notes if x.id == rest[0]][0]; return (o.x, o.y)
        if kind == "exit":
            e = lv.exits[0]; return (e.x, e.y)
        if kind == "pos":
            return (float(rest[0]), float(rest[1]))
        raise ValueError(ref)

    # ---- movement
    def walk_to(self, tx, tol=1.5, limit=900):
        n = 0; last = self.p.x; stuck = 0
        while abs(self.p.cx - tx) > tol:
            if self.room.done: return
            d = 1 if tx > self.p.cx else -1
            # ease in when close to avoid overshoot on small plates
            dist = abs(self.p.cx - tx)
            close = dist < 3.0
            press = (not close) or abs(self.p.vx) < 22
            self.tick(left=(d < 0 and press), right=(d > 0 and press))
            n += 1
            if n > limit: raise RuntimeError(f"walk_to({tx:.0f}) timed out at x={self.p.cx:.0f}")
            if abs(self.p.x - last) < 0.01: stuck += 1
            else: stuck = 0
            last = self.p.x
            if stuck > 90: raise RuntimeError(f"stuck walking to {tx:.0f} at x={self.p.cx:.0f},y={self.p.y:.0f}")
        # settle
        for _ in range(8): self.tick()

    def wait_grounded(self, d=0, hold_jump=False):
        n = 0
        while True:
            self.tick(left=d < 0, right=d > 0, jump_held=hold_jump and self.p.vy < 0)
            n += 1
            if self.p.on_ground and n > 3: return
            if n > 400: raise RuntimeError("never landed")

    def do_edge(self, e, src=None):
        kind, tgt, tx, d, lx = e
        if kind == "walk":
            self.walk_to(lx); return
        if kind == "ride":
            self.walk_to(tx)
            el = [x for x in self.room.level.elevators if x.id == tgt.elev][0]
            n = 0
            while abs(el.y - el.y_up) > 0.6:
                self.tick(); n += 1
                if n > 1200: raise RuntimeError(f"elevator {el.id} never arrived (is it powered?)")
            for _ in range(10): self.tick()
            return
        # run-up: start a few px back so we cross the takeoff point at full speed
        start = tx - d * 12
        if src is not None:
            start = max(src.x0, min(src.x1, start))
        self.walk_to(start, tol=1.2)
        n = 0
        while (self.p.cx + self.p.vx * config.FIXED_DT + (d * 0.5) - tx) * d < 0:
            self.tick(left=d < 0, right=d > 0); n += 1
            if n > 200: raise RuntimeError("run-up failed")
        if kind == "jump":
            self.tick(left=d < 0, right=d > 0, jump_pressed=True, jump_held=True)
            self.wait_grounded(d, hold_jump=True)
        else:
            n = 0
            while self.p.on_ground and n < 60:
                self.tick(left=d < 0, right=d > 0); n += 1
            self.wait_grounded(d)

    def go_to(self, ref):
        tx, ty = self.resolve(ref)
        for attempt in range(6):
            start = self.cur_seg()
            goal = seg_at(self.segs, tx, ty, 6.0)
            if goal is None: raise RuntimeError(f"no standing surface for {ref} at ({tx:.0f},{ty:.0f})")
            if start is None:
                for _ in range(600):
                    self.tick()
                    start = self.cur_seg()
                    if start is not None and self.p.on_ground: break
                if start is None: raise RuntimeError(f"player not on any known surface at ({self.p.cx:.0f},{self.p.y + self.p.h:.0f})")
            if start is goal:
                self.walk_to(tx, tol=1.2); return
            path = find_path(self.segs, start, goal)
            if path is None: raise RuntimeError(f"no route {start} -> {goal} for {ref}")
            s, e = path[0]
            self.do_edge(e, s)
            if self.verbose: print("   edge", e[0], "->", e[1], f"x={self.p.cx:.0f}")
        raise RuntimeError("route did not converge for " + ref)

    def wait(self, n):
        for _ in range(n): self.tick()

    def run(self, plan):
        for tok in plan:
            op = tok[0]
            if op == "to": self.go_to(tok[1])
            elif op == "R": self.tick(record=True); self.wait(2)
            elif op == "wait": self.wait(tok[1])
            elif op == "e": self.tick(interact=True); self.wait(2)
            elif op == "back": self.tick(remove=True)
            else: raise ValueError(tok)
            if self.room.done: break
        # allow completion to register
        for _ in range(5):
            if self.room.done: break
            self.tick()
        return self.room.done


def solve(data, assets=None, verbose=False):
    bot = Bot(data, assets, verbose)
    try:
        ok = bot.run(data.get("plan", []))
        return ok, bot.steps / 60.0, ("" if ok else "plan finished but exit not reached"), bot
    except Exception as ex:
        return False, bot.steps / 60.0, f"{type(ex).__name__}: {ex}", bot


if __name__ == "__main__":
    pygame.init(); pygame.display.set_mode((config.VIRTUAL_W, config.VIRTUAL_H))
    from game.asset_manager import AssetManager
    am = AssetManager()
    want = {int(a) for a in sys.argv[1:] if a.isdigit()}
    files = sorted(glob.glob(os.path.join(config.LEVEL_DIR, "level_*.json")))
    fails = 0
    for f in files:
        data = json.load(open(f, encoding="utf-8"))
        if want and data["id"] not in want: continue
        ok, secs, why, bot = solve(data, am, verbose=bool(want))
        print(f"L{data['id']:02d} {data['name']:<24} {'SOLVED' if ok else 'FAILED'}  {secs:5.1f}s  echoes={bot.room.echoes_made}  deaths={bot.room.deaths}  {why}")
        fails += (not ok)
    sys.exit(1 if fails else 0)
