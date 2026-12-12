"""Records world-space player state every fixed step (position, facing, animation, events)."""
from game import config
from entities.echo import Recording


class RecordingSystem:
    def __init__(self):
        self.active = False
        self.frames = []
        self.start_pos = None
        self.start_facing = 1
        self.pending_events = []

    def start(self, player):
        self.active = True; self.frames = []
        self.start_pos = (player.x, player.y); self.start_facing = player.facing
        self.pending_events = []

    def note_event(self, obj_id):
        if self.active: self.pending_events.append(obj_id)

    def capture(self, player):
        if not self.active: return False
        evs = tuple(self.pending_events) if self.pending_events else None
        self.pending_events = []
        self.frames.append(player.snapshot() + (evs,))
        return len(self.frames) >= int(config.MAX_RECORD_SECONDS / config.FIXED_DT)

    @property
    def seconds(self):
        return len(self.frames) * config.FIXED_DT

    def stop(self):
        self.active = False
        rec = Recording(self.start_pos, self.frames, self.start_facing)
        self.frames = []; self.pending_events = []
        return rec

    def cancel(self):
        self.active = False; self.frames = []; self.pending_events = []
