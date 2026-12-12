"""Stack-based scene manager. Overlay scenes (pause, settings from pause) draw on top of the scene below."""


class Scene:
    overlay = False          # if True the scene beneath is drawn first

    def __init__(self, game):
        self.game = game

    def enter(self): pass
    def exit(self): pass
    def resume(self): pass
    def handle_event(self, ev): pass
    def update(self, dt): pass
    def draw(self, surf): pass


class SceneManager:
    def __init__(self):
        self.stack = []

    @property
    def current(self):
        return self.stack[-1] if self.stack else None

    def push(self, scene):
        self.stack.append(scene); scene.enter()

    def pop(self):
        s = self.stack.pop(); s.exit()
        if self.stack: self.stack[-1].resume()
        return s

    def replace(self, scene):
        while self.stack: self.stack.pop().exit()
        self.push(scene)

    def draw(self, surf):
        i = len(self.stack) - 1
        while i > 0 and self.stack[i].overlay: i -= 1
        for s in self.stack[i:]:
            s.draw(surf)
