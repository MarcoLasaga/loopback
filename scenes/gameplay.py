"""Gameplay scene: owns a Room and everything around it (camera, particles, dialogue, overlays, HUD)."""
import math, random
import pygame
from game import config
from game.scene_manager import Scene
from game.room import Room
from game.camera import Camera
from game.particles import ParticleSystem, Rain
from game.level_manager import load_level_data, vignette
from systems.dialogue_system import DialogueSystem
from ui.hud import HUD
from ui.dialogue_box import DialogueBox
from ui.menu_components import Toast, draw_paper, draw_panel, key_name
from ui.typography import BODY, SMALL, HEAD, BIG, TINY

_FOG = None


def fog_surface():
    global _FOG
    if _FOG is None:
        s = pygame.Surface((config.VIRTUAL_W + 80, 90), pygame.SRCALPHA)
        for y in range(90):
            s.fill((70, 80, 120, int(46 * (y / 90) ** 1.5)), (0, y, s.get_width(), 1))
        _FOG = s
    return _FOG


class GameplayScene(Scene):
    def __init__(self, game, level_id, chapter_card=False):
        super().__init__(game)
        self.level_id = level_id
        self.chapter_card = chapter_card
        self.state = "playing"
        self.t = 0.0; self.acc = 0.0
        self.dialogue = DialogueSystem()
        self.dbox = DialogueBox(game.assets, game.typo)
        self.toast = Toast()
        self.particles = ParticleSystem()
        self.rain = Rain(70, -16)
        self.note = None            # dict(title,text,kind)
        self.card_t = 0.0
        self.flash = 0.0
        self.result = None
        self.hud = HUD(game.assets, game.typo, game.settings["bindings"])
        self.load(level_id)

    # ------------------------------------------------------------------ level lifecycle
    def load(self, lid):
        g = self.game
        self.level_id = lid
        data = load_level_data(lid)
        sv = g.save.data
        self.room = Room(data, g.assets, collected=set(sv["collectibles"]), discovered=set(sv["graffiti"]))
        self.sheet = g.assets.sheet("protagonist", "protagonist")
        lv = self.room.level
        self.cam = Camera(lv.w, lv.h); self.cam.enabled_shake = g.settings.get("screen_shake", True)
        self.cam.snap(self.room.player.cx, self.room.player.cy)
        self.particles = ParticleSystem()
        self.acc = 0.0
        g.save.set_current(lid)
        g.audio.music(config.CHAPTERS[lv.chapter]["music"])
        g.audio.ambient(lv.data.get("ambient", {}))
        self.hud.bindings = g.settings["bindings"]
        if self.chapter_card:
            self.state = "card"; self.card_t = 0.0
        else:
            self.begin_play()

    def begin_play(self):
        self.state = "playing"
        key = self.room.level.data.get("intro")
        if key and (self.level_id not in self.game.seen_intros):
            self.game.seen_intros.add(self.level_id)
            self.start_dialogue(key)

    def restart_room(self):
        g = self.game
        def redo():
            self.chapter_card = False
            self.note = None; self.state = "playing"
            self.load(self.level_id)
            self.toast.add("ROOM RESET", "Echoes cleared", 1.6, config.PINK)
        g.audio.play("transition", 0.6)
        from game.transitions import Transition
        g.transition = Transition("wipe", 0.5, on_mid=redo)

    def start_dialogue(self, key):
        if self.dialogue.start(key, on_done=self._dialogue_done):
            self.prev_state = self.state if self.state != "dialogue" else getattr(self, "prev_state", "playing")
            self.state = "dialogue"

    def _dialogue_done(self):
        if self.room.done:
            self.finish_level()
        else:
            self.state = "playing"

    # ------------------------------------------------------------------ input
    def handle_event(self, ev):
        g = self.game; b = g.settings["bindings"]
        if ev.type != pygame.KEYDOWN: return
        k = ev.key
        advance = k in (pygame.K_RETURN, pygame.K_SPACE, pygame.key.key_code(b["interact"]))
        if self.state == "card":
            if self.card_t > 1.0 and advance: self.begin_play()
            return
        if self.state == "dialogue":
            if advance: self.dialogue.advance(); g.audio.play("ui_move", 0.5)
            return
        if self.state == "note":
            if advance or k == pygame.K_ESCAPE: self.note = None; self.state = "playing"; g.audio.play("ui_move")
            return
        if self.state == "complete":
            if self.card_t > 0.8 and advance: self.advance_after_complete()
            return
        if k == pygame.key.key_code(b["pause"]) or k == pygame.K_ESCAPE:
            from .pause_menu import PauseScene
            g.scenes.push(PauseScene(g, self)); return
        if k == pygame.key.key_code(b["reset"]):
            self.restart_room()

    # ------------------------------------------------------------------ update
    def update(self, dt):
        self.t += dt
        self.toast.update(dt); self.particles.update(dt); self.rain.update(dt)
        self.flash = max(0.0, self.flash - dt * 3)
        if self.state == "card":
            self.card_t += dt
            if self.card_t > 5.5: self.begin_play()
        elif self.state == "dialogue":
            self.dialogue.update(dt)
        elif self.state == "complete":
            self.card_t += dt
        elif self.state == "playing":
            self.acc += dt; first = True
            while self.acc >= config.FIXED_DT:
                inp = self.game.input.snapshot(first); first = False
                self.fixed_step(inp)
                self.acc -= config.FIXED_DT
                if self.state != "playing": self.acc = 0; break
        p = self.room.player
        self.cam.update(p.cx, p.cy, p.facing, dt)
        for e in self.room.echoes:
            if e.state == "PLAYING" and random.random() < 0.25: self.particles.trail(e.cx, e.cy, config.CYAN)

    def fixed_step(self, inp):
        ev = self.room.step(inp)
        self.process(ev)

    # ------------------------------------------------------------------ events
    def process(self, events):
        g = self.game; a = g.audio; lv = self.room.level
        for e in events:
            k = e[0]
            if k == "sfx":
                if e[1] == "step_quiet": a.play("step", 0.25)
                else: a.play(e[1])
            elif k == "dust": self.particles.dust(e[1], e[2], e[3], e[4] if len(e) > 4 else 4)
            elif k == "shake": self.cam.shake(e[1])
            elif k == "spark": self.particles.burst(e[1], e[2], 8, config.CYAN, 50, .4)
            elif k == "burst": self.particles.burst(e[1], e[2], 22, (250, 224, 60), 90, .6); self.flash = 0.5
            elif k == "echo_created": self.particles.burst(e[1], e[2], 26, config.CYAN, 70, .7); self.flash = 0.35
            elif k == "echo_lost": self.particles.burst(e[1], e[2], 18, (120, 160, 220), 60, .6)
            elif k == "collect": self.on_collect(e)
            elif k == "discover": self.on_discover(e[1])
            elif k == "note": self.open_lore(e[1], toast=False)
            elif k == "mural": self.on_mural(e[1])
            elif k == "dialogue": self.start_dialogue(e[1])
            elif k == "complete": self.on_complete()
        # keep the HUD up to date
        self.hud.bindings = g.settings["bindings"]

    def open_lore(self, key, toast=False):
        lore = self.dialogue.lore(key)
        if not lore: return False
        self.game.save.add_item("graffiti", key)
        self.note = {"title": lore["title"], "text": lore["text"], "kind": lore["kind"]}
        if self.state == "playing": self.state = "note"
        self.game.audio.play("discover", 0.7)
        return True

    def on_collect(self, e):
        _, cid, lore, ctype = e
        self.game.save.add_item("collectibles", cid)
        self.particles.burst(self.room.player.cx, self.room.player.cy, 12, config.YELLOW, 50, .5)
        total = len(self.game.save.data["collectibles"])
        if not self.open_lore(lore):
            self.toast.add("COLLECTED", ctype.upper(), 2.5, config.YELLOW)
        else:
            self.toast.add(f"COLLECTED  {total}/{config.TOTAL_LEVELS - 1}", None, 2.5, config.YELLOW)

    def on_discover(self, gid):
        g = [x for x in self.room.level.graffiti if x.id == gid]
        lore = self.dialogue.lore(g[0].lore) if g and g[0].lore else None
        sv = self.game.save
        if gid not in sv.data["graffiti"]: sv.add_item("graffiti", gid)
        self.game.audio.play("discover", 0.8)
        if lore:
            if g[0].popup: self.open_lore(g[0].lore)
            else: self.toast.add("GRAFFITI DISCOVERED", lore["title"], 3.4, config.PINK)
            if g[0].lore not in sv.data["graffiti"]: sv.add_item("graffiti", g[0].lore)

    def on_mural(self, mid):
        self.cam.shake(2.0, .4); self.flash = 0.6
        if mid == "m1": self.open_lore("m1")
        else: self.toast.add("THE WALL ANSWERS", "the mural changed", 3.2, config.CYAN)

    # ------------------------------------------------------------------ completion
    def on_complete(self):
        if self.state == "complete": return
        self.game.audio.play("complete")
        outro = self.room.level.data.get("outro")
        self.room.player.input_locked = True
        if outro and self.dialogue.start(outro, on_done=self._dialogue_done):
            self.state = "dialogue"
        else:
            self.finish_level()

    def finish_level(self):
        r = self.room; g = self.game; lv = r.level
        secs = r.time_s()
        g.save.complete_level(lv.id, secs, r.echoes_made)
        got = sum(1 for c in lv.collectibles if c.taken)
        self.result = {"time": secs, "echoes": r.echoes_made, "got": got, "of": len(lv.collectibles), "deaths": r.deaths}
        self.state = "complete"; self.card_t = 0.0

    def advance_after_complete(self):
        g = self.game; lid = self.level_id
        self.game.audio.play("ui_select")
        if lid >= config.TOTAL_LEVELS:
            from .ending import EndingScene
            g.change_scene(lambda: EndingScene(g), "fade", 1.4)
            return
        nxt = lid + 1
        card = any(info["levels"][0] == nxt for info in config.CHAPTERS.values())
        def make():
            self.chapter_card = card; self.note = None
            self.load(nxt)
            return self
        from game.transitions import Transition
        g.transition = Transition("wipe", 0.6, on_mid=make)

    # ------------------------------------------------------------------ drawing
    def draw(self, surf):
        g = self.game; assets = g.assets; room = self.room; lv = room.level; W, H = config.VIRTUAL_W, config.VIRTUAL_H
        if self.state == "card":
            self.draw_card(surf); return
        cam = self.cam.offset()
        lv.draw_back(surf, cam, assets, self.t)
        lv.draw_world(surf, cam, assets, self.t)
        if room.rec.active and room.rec.start_pos:
            sx, sy = room.rec.start_pos
            pygame.draw.ellipse(surf, config.CYAN, (int(sx + 6 - cam[0] - 8), int(sy + 30 - cam[1] - 2), 16, 5), 1)
        for e in room.echoes:
            e.draw(surf, assets, self.sheet, cam, self.t)
        room.player.draw(surf, assets, self.sheet, cam, recording=room.rec.active, t=self.t)
        self.particles.draw(surf, cam)
        lv.draw_front(surf, cam, assets, self.t)
        if lv.weather == "rain": self.rain.draw(surf)
        fs = fog_surface()
        surf.blit(fs, (-int(self.t * 6) % 80 - 80 + 0, H - 90))
        surf.blit(vignette(), (0, 0))
        if self.flash > 0:
            fl = pygame.Surface((W, H), pygame.SRCALPHA); fl.fill((200, 250, 255, int(90 * self.flash))); surf.blit(fl, (0, 0))
        self.hud.draw(surf, room, self.t, cam)
        self.toast.draw(surf, g.typo)
        if self.state == "dialogue": self.dbox.draw(surf, self.dialogue, self.t)
        if self.note:
            dim = pygame.Surface((W, H), pygame.SRCALPHA); dim.fill((4, 4, 12, 170)); surf.blit(dim, (0, 0))
            draw_paper(surf, g.typo, g.assets, (W // 2 - 160, H // 2 - 80, 320, 160), self.note["title"], self.note["text"], self.note["kind"], self.t,
                       f"[{key_name(g.settings['bindings']['interact'])}] close")
        if self.state == "complete": self.draw_complete(surf)

    def draw_card(self, surf):
        g = self.game; W, H = config.VIRTUAL_W, config.VIRTUAL_H
        ch = self.room.level.chapter; info = config.CHAPTERS[ch]; txt = g.story["chapters"][str(ch)]
        bg = g.assets.image(f"environments/backgrounds/{self.room.level.data['bg']}.png", False)
        surf.blit(bg, (-int(self.card_t * 8) % max(1, bg.get_width() - W), 0))
        a = min(1.0, self.card_t / 0.8)
        dim = pygame.Surface((W, H), pygame.SRCALPHA); dim.fill((4, 4, 14, int(235 - 40 * a))); surf.blit(dim, (0, 0))
        g.typo.draw(surf, f"CHAPTER {ch}", (W // 2, 84), HEAD, config.CYAN, align="center")
        g.typo.draw(surf, txt["title"], (W // 2, 102), BIG, tuple(int(c * a) for c in config.YELLOW), align="center")
        for i, line in enumerate(txt["lines"]):
            aa = max(0.0, min(1.0, (self.card_t - 1 - i * 0.8) / 0.8))
            g.typo.draw(surf, line, (W // 2, 144 + i * 14), BODY, tuple(int(c * aa) for c in config.OFFWHITE), align="center")
        if self.card_t > 1.0 and int(self.t * 2) % 2 == 0:
            g.typo.draw(surf, f"[{key_name(g.settings['bindings']['interact'])}] continue", (W // 2, H - 22), SMALL, (140, 146, 180), align="center")

    def draw_complete(self, surf):
        g = self.game; W, H = config.VIRTUAL_W, config.VIRTUAL_H; r = self.result
        a = min(1.0, self.card_t / 0.5)
        dim = pygame.Surface((W, H), pygame.SRCALPHA); dim.fill((4, 4, 14, int(190 * a))); surf.blit(dim, (0, 0))
        draw_panel(surf, (W // 2 - 120, 70, 240, 130), int(240 * a), config.YELLOW)
        g.typo.draw(surf, "ROOM CLEARED", (W // 2, 78), BIG, config.YELLOW, align="center")
        g.typo.draw(surf, self.room.level.name.upper(), (W // 2, 112), BODY, config.CYAN, align="center")
        m = int(r["time"] // 60); s = int(r["time"] % 60)
        lines = [f"Time        {m}:{s:02d}", f"Echoes made   {r['echoes']}", f"Keepsakes     {r['got']}/{r['of']}" if r["of"] else "Keepsakes     -", f"Falls / sparks  {r['deaths']}"]
        for i, l in enumerate(lines):
            g.typo.draw(surf, l, (W // 2 - 70, 130 + i * 12), BODY, config.OFFWHITE)
        if self.card_t > 0.8 and int(self.t * 2) % 2 == 0:
            g.typo.draw(surf, f"[{key_name(g.settings['bindings']['interact'])}] continue", (W // 2, 186), SMALL, (160, 166, 200), align="center")
