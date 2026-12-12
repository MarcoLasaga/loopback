"""Axis-separated AABB collision, independent of rendering. Rects are (x, y, w, h) tuples."""


def overlaps(a, b):
    return a[0] < b[0] + b[2] and a[0] + a[2] > b[0] and a[1] < b[1] + b[3] and a[1] + a[3] > b[1]


def move_body(b, solids, oneways, dt):
    """Moves body `b` (needs x,y,w,h,vx,vy) and resolves against solids / one-way tops.
    Returns (grounded, hit_wall, hit_ceiling)."""
    prev_bottom = b.y + b.h
    hit_wall = hit_ceiling = False
    # --- horizontal
    b.x += b.vx * dt
    for s in solids:
        if overlaps((b.x, b.y, b.w, b.h), s):
            if b.vx > 0:
                b.x = s[0] - b.w
            elif b.vx < 0:
                b.x = s[0] + s[2]
            else:
                b.x = s[0] - b.w if (b.x + b.w / 2) < (s[0] + s[2] / 2) else s[0] + s[2]
            b.vx = 0; hit_wall = True
    # --- vertical
    b.y += b.vy * dt
    grounded = False
    for s in solids:
        if overlaps((b.x, b.y, b.w, b.h), s):
            if b.vy >= 0:
                b.y = s[1] - b.h; grounded = True
            else:
                b.y = s[1] + s[3]; hit_ceiling = True
            b.vy = 0
    if b.vy >= 0:
        bottom = b.y + b.h
        for o in oneways:
            if b.x + b.w > o[0] and b.x < o[0] + o[2] and prev_bottom <= o[1] + 0.01 and bottom >= o[1]:
                b.y = o[1] - b.h; b.vy = 0; grounded = True
    b.on_ground = grounded
    return grounded, hit_wall, hit_ceiling


def approach(v, target, delta):
    if v < target: return min(v + delta, target)
    return max(v - delta, target)
