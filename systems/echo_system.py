"""Owns every active Echo of a room: creation limit, playback, removal, hazard deaths."""
from game import config
from game.collision import overlaps
from entities.echo import Echo, CREATED


class EchoSystem:
    def __init__(self, max_echoes=config.MAX_ECHOES):
        self.max = max_echoes
        self.echoes = []

    @property
    def count(self):
        return len(self.echoes)

    def full(self):
        return self.count >= self.max

    def add(self, recording):
        e = Echo(recording); self.echoes.append(e); return e

    def remove_latest(self):
        if not self.echoes: return None
        e = self.echoes.pop(); e.remove(); return e

    def clear(self):
        for e in self.echoes: e.remove()
        self.echoes = []

    def step(self, level, events):
        """Advance all echoes one step; each is fully independent (own index/state)."""
        for e in list(self.echoes):
            was = e.state
            fired = e.step(level)
            if was == CREATED and e.state != CREATED:
                events.append(("sfx", "echo_play"))
            for obj_id in fired:
                level.activate_by_id(obj_id, "echo", events)
            if e.state != CREATED:
                for h in level.hazards:
                    if not h.off and overlaps(e.rect, h.rect):
                        e.remove(); self.echoes.remove(e)
                        events.append(("echo_lost", e.cx, e.cy)); events.append(("sfx", "hazard"))
                        break

    def actors(self):
        return [("echo", e) for e in self.echoes if e.state != CREATED]
