"""The protagonist: responsive platformer movement with coyote time, jump buffering,
variable jump height, landing, interaction and damage states."""
import math
import pygame
from game import config
from game.collision import move_body, approach
from .entity import Body, draw_character


class Player(Body):
    def __init__(self, spawn_x, spawn_y):
        super().__init__(spawn_x - config.PLAYER_W / 2, spawn_y - config.PLAYER_H, config.PLAYER_W, config.PLAYER_H)
        self.spawn = (self.x, self.y)
        self.facing = 1
        self.coyote = 0.0; self.buffer = 0.0; self.jumping = False
        self.move_time = 0.0; self.idle_time = 0.0
        self.land_t = 0.0; self.hurt_t = 0.0; self.interact_t = 0.0; self.create_t = 0.0
        self.anim = "idle"; self.anim_t = 0.0
        self.alive = True; self._step_parity = 0
        self.look_back = 0.0
        self.input_locked = False

    # ------------------------------------------------------------------
    def teleport(self, x, y, facing=None):
        self.x, self.y = x, y; self.vx = self.vy = 0.0
        if facing is not None: self.facing = facing

    def respawn(self):
        self.teleport(*self.spawn, facing=1); self.alive = True; self.hurt_t = 0.0

    # ------------------------------------------------------------------
    def step(self, inp, level, dt):
        ev = []
        solids, oneways = level.colliders()
        was_ground = self.on_ground
        pre_vy = self.vy
        move = 0 if self.input_locked else inp.move
        self.coyote = config.COYOTE_TIME if self.on_ground else self.coyote - dt
        self.buffer = config.JUMP_BUFFER if (inp.jump_pressed and not self.input_locked) else self.buffer - dt
        # --- horizontal
        if move:
            self.facing = move
            acc = config.GROUND_ACCEL if self.on_ground else config.AIR_ACCEL
            if self.vx * move < 0: acc *= 1.6
            self.vx = approach(self.vx, move * config.MAX_SPEED, acc * dt)
            self.move_time += dt; self.idle_time = 0.0
        else:
            dec = config.GROUND_DECEL if self.on_ground else config.AIR_DECEL
            self.vx = approach(self.vx, 0.0, dec * dt)
            self.move_time = 0.0; self.idle_time += dt
        # --- jump
        if self.buffer > 0 and self.coyote > 0:
            self.vy = config.JUMP_VELOCITY; self.buffer = 0; self.coyote = 0; self.jumping = True
            ev.append(("sfx", "jump")); ev.append(("dust", self.cx, self.y + self.h, 0))
        if self.jumping and self.vy < -60 and (inp.jump_released or not inp.jump_held):
            self.vy *= config.JUMP_CUT; self.jumping = False
        if self.vy >= 0: self.jumping = False
        g = config.GRAVITY * (config.FALL_GRAVITY_MULT if self.vy > 0 else 1.0)
        self.vy = min(self.vy + g * dt, config.MAX_FALL)
        # --- move
        move_body(self, solids, oneways, dt)
        # --- landing
        if self.on_ground and not was_ground and pre_vy > 140:
            self.land_t = config.LAND_ANIM_TIME
            ev.append(("sfx", "land")); ev.append(("dust", self.cx, self.y + self.h, 1))
            if pre_vy > 330: ev.append(("shake", 1.4))
        # --- timers
        self.land_t = max(0.0, self.land_t - dt); self.hurt_t = max(0.0, self.hurt_t - dt)
        self.interact_t = max(0.0, self.interact_t - dt); self.create_t = max(0.0, self.create_t - dt)
        self._animate(dt, ev)
        # --- fell out of the world
        if self.y > level.h + 40:
            ev.append(("died", "fall"))
        return ev

    def _animate(self, dt, ev):
        if self.hurt_t > 0: a = "land"
        elif not self.on_ground:
            a = "jump_start" if self.vy < -200 else "jump_rise" if self.vy < -60 else "jump_apex" if self.vy < 60 else "fall"
        elif self.land_t > 0: a = "land"
        elif abs(self.vx) > 8: a = "run" if self.move_time > config.RUN_ANIM_AFTER else "walk"
        else: a = "idle"
        if a != self.anim:
            self.anim = a; self.anim_t = 0.0 if a in ("idle", "walk", "run") or a != "idle" else 0.0
        else:
            self.anim_t += dt
        if a in ("walk", "run"):
            fps = 9 if a == "walk" else 12
            par = int(self.anim_t * fps) % 5
            if par in (1, 3) and par != self._step_parity:
                ev.append(("sfx", "step_quiet"))
            self._step_parity = par if par in (1, 3) else self._step_parity
            if a == "run" and int(self.anim_t * 12) % 5 == 0 and abs(self.vx) > 90:
                ev.append(("dust", self.cx, self.y + self.h, -self.facing, 1))
        # idle variation: glance back every few seconds
        self.look_back = 1.0 if (self.anim == "idle" and (self.idle_time % 7.0) > 5.6) else 0.0

    # ------------------------------------------------------------------
    def snapshot(self):
        """Compact per-step state used for echo recording (world-space)."""
        return (round(self.x, 2), round(self.y, 2), self.facing, self.anim, round(self.anim_t, 3), bool(self.on_ground))

    def draw(self, surf, assets, sheet, cam, recording=False, t=0.0):
        if not self.alive: return
        facing = -self.facing if self.look_back else self.facing
        off = (0, 0)
        if self.interact_t > 0: off = (self.facing * 1, -1 if self.interact_t > .12 else 0)
        if self.hurt_t > 0 and int(t * 20) % 2 == 0: return
        img = draw_character(surf, assets, sheet, self.anim, self.anim_t, facing, self, cam, offset=off)
        if recording:
            pulse = 0.5 + 0.5 * math.sin(t * 8)
            pygame.draw.circle(surf, (230, 50, 60) if pulse > .4 else (120, 30, 40), (int(self.cx - cam[0] + 7), int(self.y - cam[1] - 7)), 2)
            pygame.draw.circle(surf, (14, 12, 22), (int(self.cx - cam[0] + 7), int(self.y - cam[1] - 7)), 3, 1)
        if self.create_t > 0:
            r = int((1 - self.create_t / .4) * 22) + 4
            pygame.draw.circle(surf, config.CYAN, (int(self.cx - cam[0]), int(self.cy - cam[1])), r, 1)
