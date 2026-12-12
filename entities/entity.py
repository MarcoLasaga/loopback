from game import config


class Body:
    """Axis-aligned physics body. (x, y) is the top-left corner."""
    def __init__(self, x, y, w, h):
        self.x, self.y, self.w, self.h = float(x), float(y), w, h
        self.vx = self.vy = 0.0
        self.on_ground = False

    @property
    def rect(self):
        return (self.x, self.y, self.w, self.h)

    @property
    def feet(self):
        return (self.x, self.y + self.h - 4, self.w, 6)

    @property
    def cx(self):
        return self.x + self.w / 2

    @property
    def cy(self):
        return self.y + self.h / 2


def draw_character(surf, assets, sheet, anim, anim_t, facing, body, cam, echo=False, alpha=255, offset=(0, 0)):
    fps = {"idle": 5, "walk": 9, "run": 12}.get(anim, 8)
    frames = sheet[("echo_" if echo else "") + ("r" if facing >= 0 else "l")][anim]
    idx = int(anim_t * fps) % len(frames) if len(frames) > 1 else 0
    img = frames[idx]
    x = int(body.x + body.w / 2 - img.get_width() / 2 - cam[0] + offset[0])
    y = int(body.y + body.h - img.get_height() + 1 - cam[1] + offset[1])
    if alpha < 255:
        img = img.copy(); img.set_alpha(alpha)
    surf.blit(img, (x, y))
    return img
