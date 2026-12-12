"""Keyboard input with rebindable actions. Edge presses are latched per frame and
consumed by the first fixed step so that no press is lost or double counted."""
import pygame

ACTIONS = ["left", "right", "jump", "interact", "record", "remove", "reset", "pause"]
ALIASES = {"left": [pygame.K_LEFT], "right": [pygame.K_RIGHT], "jump": [pygame.K_w, pygame.K_UP]}


class Inputs:
    """Snapshot for one fixed step."""
    __slots__ = ("left", "right", "jump_held", "jump_pressed", "jump_released", "interact", "record", "remove", "reset", "pause")

    def __init__(self, **kw):
        for s in self.__slots__:
            setattr(self, s, kw.get(s, False))

    @property
    def move(self):
        return (1 if self.right else 0) - (1 if self.left else 0)


class InputManager:
    def __init__(self, bindings):
        self.set_bindings(bindings)
        self.pressed = set(); self.released = set()

    def set_bindings(self, bindings):
        self.bindings = dict(bindings)
        self.keys = {a: pygame.key.key_code(k) for a, k in self.bindings.items()}

    def begin_frame(self):
        self.pressed.clear(); self.released.clear()

    def feed(self, event):
        if event.type == pygame.KEYDOWN:
            for a, k in self.keys.items():
                if event.key == k: self.pressed.add(a)
            for a, ks in ALIASES.items():
                if event.key in ks: self.pressed.add(a)
        elif event.type == pygame.KEYUP:
            for a, k in self.keys.items():
                if event.key == k: self.released.add(a)
            for a, ks in ALIASES.items():
                if event.key in ks: self.released.add(a)

    def held(self, action):
        pk = pygame.key.get_pressed()
        if pk[self.keys[action]]:
            return True
        return any(pk[k] for k in ALIASES.get(action, []))

    def snapshot(self, first_step):
        p = self.pressed if first_step else set()
        r = self.released if first_step else set()
        return Inputs(left=self.held("left"), right=self.held("right"), jump_held=self.held("jump"),
                      jump_pressed="jump" in p, jump_released="jump" in r, interact="interact" in p,
                      record="record" in p, remove="remove" in p, reset="reset" in p, pause="pause" in p)

    def just_pressed(self, action):
        return action in self.pressed
