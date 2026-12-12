"""Signal evaluation: plates, switches, murals -> doors, bridges, elevators, hazards, exit."""
from game import config
from game.collision import overlaps
from .interaction_system import can_use


def satisfied(sig, needs, mode="all"):
    if not needs:
        return True
    vals = [sig.get(n, False) for n in needs]
    return all(vals) if mode == "all" else any(vals)


class PuzzleSystem:
    def update(self, level, actors, dt, events):
        sig = level.signals
        # pressure plates (player + echoes)
        for p in level.plates:
            occ = any(can_use(k, "plate") and a.on_ground and overlaps(a.rect, p.trigger) for k, a in actors)
            if occ != p.pressed:
                events.append(("sfx", "plate_on" if occ else "plate_off"))
            p.pressed = occ; sig[p.id] = occ
        # echo switches (timed)
        for s in level.eswitches:
            if s.on and s.time:
                s.remaining -= dt
                if s.remaining <= 0:
                    s.on = False; events.append(("sfx", "plate_off"))
            sig[s.id] = s.on
        for s in level.switches:
            sig[s.id] = s.on
        # murals: every zone held at once
        for m in level.murals:
            for i in range(len(m.zones)):
                zr = m.zone_rect(i)
                m.filled[i] = any(can_use(k, "mural") and a.on_ground and overlaps(a.rect, zr) for k, a in actors)
            now = all(m.filled)
            if now and not m.complete:
                events.append(("sfx", "discover")); events.append(("mural", m.id))
            if now or not m.latch:
                m.complete = now or m.complete and m.latch
            sig[m.id] = m.complete
        # outputs
        for d in level.doors:
            sat = satisfied(sig, d.needs, d.mode)
            if d.latch and sat: d.latched = True
            now = sat or d.latched
            if now != d.open:
                events.append(("sfx", "door")); events.append(("shake", 0.8))
            d.open = now
        for b in level.bridges:
            sat = satisfied(sig, b.needs, b.mode)
            if b.time:
                if sat: b.remaining = b.time
                else: b.remaining = max(0.0, b.remaining - dt)
                now = b.remaining > 0
            else:
                now = sat
            if now != b.active: events.append(("sfx", "switch"))
            b.active = now
        for h in level.hazards:
            if h.off_when: h.off = satisfied(sig, h.off_when, h.mode)
        for e in level.exits:
            e.open = satisfied(sig, e.needs)
        level.dirty = True
