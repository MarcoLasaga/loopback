import random, math
import pygame
from . import config


class Particle:
    __slots__ = ("x", "y", "vx", "vy", "life", "max", "color", "size", "grav", "fade")

    def __init__(self, x, y, vx, vy, life, color, size=1, grav=0.0):
        self.x, self.y, self.vx, self.vy = x, y, vx, vy
        self.life = self.max = life; self.color = color; self.size = size; self.grav = grav


class ParticleSystem:
    def __init__(self):
        self.p = []

    def burst(self, x, y, n, color, speed=60, life=0.5, size=1, grav=120, up=0.0):
        for _ in range(n):
            a = random.uniform(0, math.tau); s = random.uniform(.3, 1) * speed
            self.p.append(Particle(x, y, math.cos(a) * s, math.sin(a) * s - up, life * random.uniform(.6, 1.2), color, size, grav))

    def dust(self, x, y, direction=0, n=4):
        for _ in range(n):
            self.p.append(Particle(x + random.uniform(-3, 3), y, -direction * random.uniform(5, 25) + random.uniform(-10, 10),
                                   -random.uniform(5, 25), random.uniform(.25, .45), (170, 170, 182), 1, 30))

    def trail(self, x, y, color):
        self.p.append(Particle(x + random.uniform(-3, 3), y + random.uniform(-4, 4), random.uniform(-4, 4), random.uniform(-12, -2), .5, color, 1, -4))

    def update(self, dt):
        alive = []
        for q in self.p:
            q.life -= dt
            if q.life <= 0: continue
            q.vy += q.grav * dt; q.x += q.vx * dt; q.y += q.vy * dt
            alive.append(q)
        self.p = alive[-600:]

    def draw(self, surf, cam):
        cx, cy = cam
        for q in self.p:
            a = max(0.0, q.life / q.max)
            col = tuple(int(c * (0.4 + 0.6 * a)) for c in q.color)
            surf.fill(col, (int(q.x - cx), int(q.y - cy), q.size, q.size))


class Rain:
    """Screen-space rain; cheap and cached into a small list of streaks."""
    def __init__(self, count=90, wind=-18):
        self.drops = [[random.uniform(0, config.VIRTUAL_W), random.uniform(0, config.VIRTUAL_H), random.uniform(190, 260)] for _ in range(count)]
        self.wind = wind

    def update(self, dt):
        for d in self.drops:
            d[1] += d[2] * dt; d[0] += self.wind * dt
            if d[1] > config.VIRTUAL_H:
                d[1] = -6; d[0] = random.uniform(0, config.VIRTUAL_W + 40)
            if d[0] < -4: d[0] += config.VIRTUAL_W + 8

    def draw(self, surf):
        for x, y, s in self.drops:
            surf.fill((150, 170, 210), (int(x), int(y), 1, 3 if s > 225 else 2))
