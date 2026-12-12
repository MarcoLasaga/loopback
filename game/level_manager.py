"""Level = data + live puzzle state + rendering of the world. LevelManager loads/validates JSON."""
import json, os, math, random
import numpy as np
import pygame
from . import config
from .collision import overlaps
from entities.platform import Solid, OneWay, Bridge, Elevator
from entities.pressure_plate import Plate
from entities.switches import Switch, EchoSwitch, Mural
from entities.doors import Door
from entities.hazards import Hazard
from entities.collectibles import Collectible
from entities.interactables import Note, Prop, GraffitiPiece, Trigger, ExitDoor
from systems.puzzle_system import PuzzleSystem, satisfied
from systems.interaction_system import can_use
from systems.graffiti_system import GraffitiSystem

_GLOW = {}
_GHOST = {}
_SKY = {}
_SKYLINE = {}
_VIGNETTE = None


def glow(radius, color):
    key = (radius, color)
    if key not in _GLOW:
        n = radius * 2
        yy, xx = np.mgrid[0:n, 0:n]
        d = np.sqrt((xx - radius) ** 2 + (yy - radius) ** 2) / radius
        k = np.clip(1 - d, 0, 1) ** 2
        arr = np.zeros((n, n, 3), np.uint8)
        for i in range(3): arr[..., i] = (k * color[i]).astype(np.uint8)
        s = pygame.Surface((n, n)); pygame.surfarray.blit_array(s, arr.swapaxes(0, 1)); _GLOW[key] = s
    return _GLOW[key]


def sky_surface(top, bottom):
    key = (top, bottom)
    if key not in _SKY:
        s = pygame.Surface((config.VIRTUAL_W, config.VIRTUAL_H))
        for y in range(config.VIRTUAL_H):
            t = y / config.VIRTUAL_H
            s.fill(tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3)), (0, y, config.VIRTUAL_W, 1))
        _SKY[key] = s
    return _SKY[key]


def skyline_surface(width, seed, color, lit):
    key = (width, seed, color, lit)
    if key not in _SKYLINE:
        rnd = random.Random(seed)
        s = pygame.Surface((width, config.VIRTUAL_H), pygame.SRCALPHA)
        x = 0
        while x < width:
            bw = rnd.randint(22, 46); bh = rnd.randint(60, 150); top = 190 - bh
            pygame.draw.rect(s, color, (x, top, bw, 270 - top))
            for wy in range(top + 6, 200, 9):
                for wx in range(x + 4, x + bw - 4, 7):
                    if rnd.random() < 0.18:
                        s.fill(lit, (wx, wy, 2, 3))
            x += bw + rnd.randint(0, 6)
        _SKYLINE[key] = s
    return _SKYLINE[key]


def vignette():
    global _VIGNETTE
    if _VIGNETTE is None:
        W, H = config.VIRTUAL_W, config.VIRTUAL_H
        yy, xx = np.mgrid[0:H, 0:W]
        d = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
        a = np.clip((d - 0.55) / 0.9, 0, 1) ** 1.6 * 150
        s = pygame.Surface((W, H), pygame.SRCALPHA)
        arr = np.zeros((W, H, 4), np.uint8); arr[..., 0:3] = (6, 6, 14); arr[..., 3] = a.T.astype(np.uint8)
        pygame.surfarray.blit_array(s, arr[..., :3]); pygame.surfarray.pixels_alpha(s)[:] = arr[..., 3]
        _VIGNETTE = s
    return _VIGNETTE


class Level:
    def __init__(self, data):
        self.data = data
        self.id = data["id"]; self.chapter = data["chapter"]; self.name = data["name"]
        self.w, self.h = data["size"]
        self.style = data.get("style", "concrete")
        self.max_echoes = data.get("max_echoes", config.MAX_ECHOES)
        self.objective = data.get("objective", "Reach the exit.")
        self.spawn = tuple(data["spawn"])
        self.signals = {}
        self.solids = [Solid(s, self.style) for s in data.get("solids", [])]
        self.oneways = [OneWay(o) for o in data.get("oneways", [])]
        self.plates = [Plate(p) for p in data.get("plates", [])]
        self.doors = [Door(d) for d in data.get("doors", [])]
        self.bridges = [Bridge(b) for b in data.get("bridges", [])]
        self.elevators = [Elevator(e) for e in data.get("elevators", [])]
        self.eswitches = [EchoSwitch(e) for e in data.get("eswitches", [])]
        self.switches = [Switch(s) for s in data.get("switches", [])]
        self.murals = [Mural(m) for m in data.get("murals", [])]
        self.hazards = [Hazard(h) for h in data.get("hazards", [])]
        self.collectibles = [Collectible(c) for c in data.get("collectibles", [])]
        self.notes = [Note(n) for n in data.get("notes", [])]
        self.props = [Prop(p) for p in data.get("props", [])]
        self.graffiti = [GraffitiPiece(g) for g in data.get("graffiti", [])]
        self.triggers = [Trigger(t, i) for i, t in enumerate(data.get("triggers", []))]
        self.exits = [ExitDoor(data["exit"])]
        self.tips = data.get("tips", [])
        self.figures = data.get("figures", [])
        self.puzzles = PuzzleSystem(); self.graf_sys = GraffitiSystem()
        self.dirty = True; self._col = None
        self.static_surf = None
        self.time = 0.0
        self.weather = data.get("weather", "none")
        self.tone = tuple(data.get("tone", (170, 172, 190)))
        self.sky = data.get("sky", [(20, 22, 46), (70, 50, 90)])
        self.seed = self.id * 7919

    # ------------------------------------------------------------ ids / lookups
    def by_id(self, oid):
        for coll in (self.eswitches, self.switches):
            for o in coll:
                if o.id == oid: return o
        return None

    def activate_by_id(self, oid, actor_kind, events):
        from systems.interaction_system import activate
        o = self.by_id(oid)
        if o: activate(self, o, actor_kind, events)

    # ------------------------------------------------------------ colliders
    def colliders(self):
        if self._col is None or self.dirty:
            sol = [s.rect for s in self.solids]
            sol += [d.rect for d in self.doors if d.solid]
            sol += [b.rect for b in self.bridges if b.solid]
            sol += [e.rect for e in self.elevators]
            self._col = (sol, [o.rect for o in self.oneways]); self.dirty = False
        return self._col

    # ------------------------------------------------------------ simulation steps
    def pre_step(self, player, dt):
        """Move elevators (carrying the player) using last step's signals."""
        for e in self.elevators:
            powered = satisfied(self.signals, e.needs, e.mode)
            riding = (player.on_ground and abs(player.y + player.h - e.y) < 2.5 and
                      player.x + player.w > e.x and player.x < e.x + e.w)
            e.update(powered and riding, dt)
            if riding and e.dy: player.y += e.dy
            if e.dy: self.dirty = True

    def post_step(self, player, echo_actors, dt, events):
        self.time += dt
        actors = [("player", player)] + echo_actors
        self.puzzles.update(self, actors, dt, events)

    def hazard_hit(self, rect):
        return any((not h.off) and overlaps(rect, h.rect) for h in self.hazards)

    def tip_for(self, x):
        for t in self.tips:
            if t["x0"] <= x <= t["x1"]: return t["text"]
        return None

    # ------------------------------------------------------------ rendering
    def build_static(self, assets):
        s = pygame.Surface((self.w, self.h), pygame.SRCALPHA)
        for so in self.solids: so.draw(s, (0, 0), assets)
        self.static_surf = s

    def draw_back(self, surf, cam, assets, t):
        W = config.VIRTUAL_W
        surf.blit(sky_surface(tuple(self.sky[0]), tuple(self.sky[1])), (0, 0))
        sl = skyline_surface(int(W + (self.w) * 0.12) + 8, self.seed, tuple(self.data.get("skyline", (24, 22, 44))), (250, 214, 120))
        surf.blit(sl, (-int(cam[0] * 0.12), -20))
        bg = assets.background(self.data["bg"], self.w, self.tone)
        off = int(cam[0] * 0.35)
        surf.blit(bg, (-off, 0))

    def draw_world(self, surf, cam, assets, t):
        for p in self.props:
            if not p.front: p.draw(surf, cam, assets, t)
        for g in self.graffiti: g.draw(surf, cam, assets, t)
        for m in self.murals: m.draw_wall(surf, cam, assets, t)
        for n in self.notes: n.draw(surf, cam, assets, t)
        for m in self.murals: m.draw_floor(surf, cam, assets, t)
        if self.static_surf is None: self.build_static(assets)
        surf.blit(self.static_surf, (0, 0), (cam[0], cam[1], config.VIRTUAL_W, config.VIRTUAL_H))
        for o in self.oneways: o.draw(surf, cam, assets)
        for b in self.bridges: b.draw(surf, cam, assets, t)
        for e in self.elevators: e.draw(surf, cam, assets, t)
        for p in self.plates: p.draw(surf, cam, assets, t)
        for h in self.hazards: h.draw(surf, cam, assets, t)
        for s in self.switches: s.draw(surf, cam, assets, t)
        for s in self.eswitches: s.draw(surf, cam, assets, t)
        for e in self.exits: e.draw(surf, cam, assets, t)
        for c in self.collectibles: c.draw(surf, cam, assets, t)
        for d in self.doors: d.draw(surf, cam, assets, t)
        self.draw_figures(surf, cam, assets, t)

    def draw_figures(self, surf, cam, assets, t):
        """Looping 'memory' figures of neighbours: translucent, violet, purely atmospheric."""
        for f in self.figures:
            sheet = assets.sheet("npcs", f["npc"])
            x = f["x"]; facing = f.get("facing", 1); anim = f.get("anim", "idle")
            if f.get("x1") is not None:
                span = f["x1"] - f["x"]; ph = (t * f.get("speed", 22) / max(1, span)) % 2.0
                x = f["x"] + (ph if ph < 1 else 2 - ph) * span; facing = 1 if ph < 1 else -1; anim = "walk"
            frames = sheet["r" if facing >= 0 else "l"][anim]
            img = frames[int(t * (9 if anim == "walk" else 5) + f["x"]) % len(frames)]
            key = (f["npc"], anim, id(img))
            ghost = _GHOST.get(key)
            if ghost is None:
                ghost = img.copy(); ghost.fill((190, 150, 255, 255), special_flags=pygame.BLEND_RGBA_MULT); ghost.set_alpha(150)
                _GHOST[key] = ghost
            flick = 0 if int(t * 7 + f["x"]) % 29 == 0 else 1
            if flick: surf.blit(ghost, (int(x - ghost.get_width() / 2 - cam[0]), int(f["y"] - ghost.get_height() + 1 - cam[1])))

    def draw_front(self, surf, cam, assets, t):
        for p in self.props:
            if p.front: p.draw(surf, cam, assets, t)
        # lamp / neon lights (additive)
        for p in self.props:
            if p.glow:
                fl = 0.85 + 0.15 * math.sin(t * 17 + p.x) * (1 if int(t * 3 + p.x) % 11 else 0.3)
                r = 46
                g = glow(r, (int(110 * fl), int(86 * fl), int(40 * fl)))
                surf.blit(g, (p.x + 8 - cam[0] - r, p.y - 44 - cam[1] - r), special_flags=pygame.BLEND_RGB_ADD)
        for e in self.eswitches:
            r = 22; g = glow(r, (20, 90, 110) if e.on else (6, 24, 34))
            surf.blit(g, (e.x + 7 - cam[0] - r, e.y + 9 - cam[1] - r), special_flags=pygame.BLEND_RGB_ADD)
        # foreground poles + sagging wires (parallax > 1)
        if self.data.get("foreground", True):
            fx = 1.3; spacing = 360
            first = int(cam[0] * fx / spacing) - 1
            for i in range(first, first + 4):
                px = i * spacing + 140 - int(cam[0] * fx)
                if -20 < px < config.VIRTUAL_W + 20:
                    surf.fill((10, 9, 16), (px, 0, 5, config.VIRTUAL_H))
                    surf.fill((10, 9, 16), (px - 8, 22, 21, 3))
                    nx = px + spacing
                    for k in range(0, spacing, 6):
                        yy = 24 + int(math.sin(k / spacing * math.pi) * 14)
                        surf.fill((12, 11, 18), (px + 2 + k, yy, 6, 1))


def level_path(level_id):
    return os.path.join(config.LEVEL_DIR, f"level_{level_id:02d}.json")


def load_level_data(level_id):
    with open(level_path(level_id), "r", encoding="utf-8") as f:
        return json.load(f)


def chapter_of(level_id):
    for c, info in config.CHAPTERS.items():
        if level_id in info["levels"]: return c
    return 1
