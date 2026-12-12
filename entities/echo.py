"""Echo: a deterministic replay of a recording. World-space positions are replayed verbatim,
so an Echo can never drift or desync, whatever the frame rate."""
import math
import pygame
from game import config
from .entity import Body, draw_character

CREATED, PLAYING, HOLDING, REMOVED = "CREATED", "PLAYING", "HOLDING", "REMOVED"


class Recording:
    def __init__(self, start_pos, frames, start_facing=1):
        self.start_pos = start_pos          # (x, y) top-left of body when recording began
        self.frames = frames                # list of (x, y, facing, anim, anim_t, grounded, events)
        self.start_facing = start_facing

    def __len__(self):
        return len(self.frames)


class Echo(Body):
    _next_id = 1

    def __init__(self, recording):
        x, y = recording.start_pos
        super().__init__(x, y, config.PLAYER_W, config.PLAYER_H)
        self.id = Echo._next_id; Echo._next_id += 1
        self.rec = recording
        self.state = CREATED
        self.timer = config.ECHO_CREATE_STEPS
        self.index = 0
        self.facing = recording.start_facing
        self.anim = "idle"; self.anim_t = 0.0
        self.trail = []
        self.age = 0

    @property
    def alive(self):
        return self.state != REMOVED

    def step(self, level):
        """Advance one fixed step. Returns list of (object_id) interact events fired this step."""
        fired = []
        self.age += 1
        if self.state == CREATED:
            self.timer -= 1
            if self.timer <= 0:
                self.state = PLAYING
        elif self.state == PLAYING:
            fr = self.rec.frames[self.index]
            self.x, self.y, self.facing, self.anim, self.anim_t, self.on_ground, evs = fr
            if evs:
                fired.extend(evs)
            self.index += 1
            if self.age % 3 == 0:
                self.trail.append((self.x, self.y, self.facing, self.anim)); self.trail = self.trail[-5:]
            if self.index >= len(self.rec.frames):
                self.state = HOLDING
                self.anim = "idle"; self.anim_t = 0.0
        elif self.state == HOLDING:
            self.anim_t += config.FIXED_DT
            self.vx = self.vy = 0
        return fired

    def remove(self):
        self.state = REMOVED

    def draw(self, surf, assets, sheet, cam, t):
        if self.state == REMOVED: return
        pulse = 0.75 + 0.25 * math.sin(t * 5 + self.id)
        if self.state == CREATED:
            k = 1 - self.timer / config.ECHO_CREATE_STEPS
            alpha = int(255 * k * pulse)
            r = int((1 - k) * 26) + 3
            pygame.draw.circle(surf, config.CYAN, (int(self.cx - cam[0]), int(self.cy - cam[1])), r, 1)
        else:
            alpha = int(235 * pulse)
        # afterimage trail
        for i, (tx, ty, tf, ta) in enumerate(self.trail[:-1]):
            ghost = Body(tx, ty, self.w, self.h)
            draw_character(surf, assets, sheet, ta, 0.0, tf, ghost, cam, echo=True, alpha=30 + i * 14)
        draw_character(surf, assets, sheet, self.anim, self.anim_t, self.facing, self, cam, echo=True, alpha=max(60, alpha))
        # holding marker: small pulsing ring at feet
        if self.state == HOLDING:
            rr = 5 + int(2 * math.sin(t * 4 + self.id))
            pygame.draw.ellipse(surf, config.CYAN, (int(self.cx - cam[0] - rr), int(self.y + self.h - cam[1] - 2), rr * 2, 4), 1)
