"""Room = one playable level instance: level state, player, echoes, recorder.
All gameplay rules live here so the game and the automated solver run the SAME code."""
from . import config
from .level_manager import Level
from entities.player import Player
from entities.echo import CREATED
from systems.recording_system import RecordingSystem
from systems.echo_system import EchoSystem
from systems import interaction_system as inter
from .collision import overlaps


class Room:
    def __init__(self, data, assets=None, collected=(), discovered=()):
        self.level = Level(data)
        self.assets = assets
        self.player = Player(*self.level.spawn)
        self.echo_sys = EchoSystem(self.level.max_echoes)
        self.rec = RecordingSystem()
        self.messages = []
        self.steps = 0
        self.done = False
        self.deaths = 0
        self.echoes_made = 0
        self.rec_start_facing = 1
        self.target = None
        self.pending_note = None
        for c in self.level.collectibles:
            if c.id in collected: c.taken = True
        for g in self.level.graffiti:
            if g.id in discovered and g.reveal.get("type") != "always":
                g.discovered = True
                if g.reveal.get("latch", True): g.revealed = True

    # -------------------------------------------------------------- helpers
    def msg(self, text, ttl=2.5):
        self.messages.append([text, ttl])

    @property
    def echoes(self):
        return self.echo_sys.echoes

    @property
    def recording(self):
        return self.rec.active

    def time_s(self):
        return self.steps * config.FIXED_DT

    # -------------------------------------------------------------- recording control
    def toggle_record(self, events):
        p = self.player
        if not self.rec.active:
            if self.echo_sys.full():
                self.msg(f"ECHO LIMIT {self.echo_sys.count}/{self.echo_sys.max} - BACKSPACE removes the latest", 3.0)
                events.append(("sfx", "error")); return
            self.rec.start(p); events.append(("sfx", "record_start")); events.append(("recording", True))
            self.msg("RECORDING... press R again to make an Echo", 2.2)
        else:
            if len(self.rec.frames) < 15:
                self.rec.cancel(); self.msg("Recording too short - cancelled"); events.append(("sfx", "error")); events.append(("recording", False)); return
            rec = self.rec.stop()
            self.echo_sys.add(rec); self.echoes_made += 1
            # rewind: the player snaps back to where the recording began
            p.teleport(rec.start_pos[0], rec.start_pos[1], rec.start_facing); p.create_t = 0.4
            events.append(("sfx", "echo_create")); events.append(("echo_created", rec.start_pos[0] + p.w / 2, rec.start_pos[1] + p.h / 2))
            events.append(("recording", False)); events.append(("shake", 1.2))

    def remove_latest(self, events):
        if self.rec.active:
            self.rec.cancel(); events.append(("recording", False)); self.msg("Recording cancelled"); events.append(("sfx", "echo_remove")); return
        e = self.echo_sys.remove_latest()
        if e:
            events.append(("sfx", "echo_remove")); events.append(("echo_lost", e.cx, e.cy)); self.msg(f"Echo removed ({self.echo_sys.count}/{self.echo_sys.max})")
        else:
            self.msg("No Echo to remove")

    # -------------------------------------------------------------- the fixed step
    def step(self, inp, dt=config.FIXED_DT):
        ev = []
        lv, p = self.level, self.player
        self.steps += 1
        if inp.remove: self.remove_latest(ev)
        if inp.record and not p.input_locked: self.toggle_record(ev)
        lv.pre_step(p, dt)
        ev += p.step(inp, lv, dt)
        # interaction (player only, recorded when the target is Echo-compatible)
        self.target = inter.find_target(lv, p, self.assets) if self.assets else None
        if inp.interact and self.target is not None and not p.input_locked:
            oid = inter.activate(lv, self.target, "player", ev)
            p.interact_t = 0.25
            if oid: self.rec.note_event(oid)
        # hazards
        if p.alive and lv.hazard_hit(p.rect):
            ev.append(("died", "hazard"))
        # recording capture after movement
        if self.rec.capture(p):
            self.toggle_record(ev)
        self.echo_sys.step(lv, ev)
        lv.post_step(p, self.echo_sys.actors(), dt, ev)
        if self.assets:
            lv.graf_sys.update(lv, p, self.echoes, self.assets, ev)
        # collectibles (player only)
        for c in lv.collectibles:
            if not c.taken and inter.can_use("player", "collectible") and overlaps(p.rect, c.rect):
                c.taken = True; ev.append(("collect", c.id, c.lore, c.ctype)); ev.append(("sfx", "collect"))
        # triggers
        for t in lv.triggers:
            if (not t.fired or not t.once) and overlaps(p.rect, t.rect):
                t.fired = True; ev.append(("dialogue", t.dialogue))
        # exit (player only)
        for e in lv.exits:
            if e.open and overlaps(p.rect, e.rect) and p.on_ground and inter.can_use("player", "exit"):
                self.done = True; ev.append(("complete",))
        # messages
        for m in self.messages: m[1] -= dt
        self.messages = [m for m in self.messages if m[1] > 0][-3:]
        for e in ev:
            if e[0] == "died":
                self.on_death(ev)
                break
        return ev

    def on_death(self, ev):
        p = self.player
        self.deaths += 1
        ev.append(("sfx", "hazard")); ev.append(("burst", p.cx, p.cy)); ev.append(("shake", 2.5))
        if self.rec.active:
            self.rec.cancel(); ev.append(("recording", False)); self.msg("Recording lost")
        p.respawn()
