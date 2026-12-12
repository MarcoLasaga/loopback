"""Who may touch what. Permissions are enforced here, in the actual interaction code."""
from game import config
from game.collision import overlaps


def can_use(actor_kind, obj_kind):
    return actor_kind in config.PERMISSIONS.get(obj_kind, set())


def graffiti_rect(g, assets):
    w, h = g.size(assets)
    return (g.x, g.y, w, h)


def find_target(level, body, assets):
    """Nearest object the player could press E on."""
    reach = config.INTERACT_REACH
    probe = (body.x - reach, body.y - 6, body.w + reach * 2, body.h + 12)
    best, best_d = None, 1e9
    cands = list(level.switches) + list(level.eswitches) + list(level.notes)
    cands += [g for g in level.graffiti if g.reveal.get("type") == "interact" and not g.revealed]
    for o in cands:
        r = o.rect if hasattr(o, "rect") and o.kind != "graffiti" else graffiti_rect(o, assets)
        if overlaps(probe, r):
            cx = r[0] + r[2] / 2
            d = abs(cx - body.cx)
            if d < best_d: best, best_d = o, d
    return best


def activate(level, obj, actor_kind, events):
    """Apply an interaction. Returns the object id if the action is replayable by an Echo."""
    if not can_use(actor_kind, obj.kind):
        return None
    if obj.kind == "switch":
        obj.on = not obj.on
        events.append(("sfx", "switch")); return None          # player only: never recorded
    if obj.kind == "eswitch":
        if obj.time:
            obj.on = True; obj.remaining = obj.time
        else:
            obj.on = not obj.on
        events.append(("sfx", "switch")); events.append(("spark", obj.x + 7, obj.y + 9))
        return obj.id
    if obj.kind == "note":
        obj.seen = True
        events.append(("note", obj.lore, obj.id)); return None
    if obj.kind == "graffiti":
        obj.revealed = True; return None
    return None
