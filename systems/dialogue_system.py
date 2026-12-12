"""Dialogue queue with typewriter timing. Content comes from data/story/story.json."""
import json, os
from game import config


class DialogueSystem:
    def __init__(self):
        p = os.path.join(config.DATA_DIR, "story", "story.json")
        with open(p, "r", encoding="utf-8") as f:
            self.story = json.load(f)
        self.lines = []; self.idx = 0; self.chars = 0.0; self.active = False; self.on_done = None
        self.speed = 48.0

    def lore(self, key):
        return self.story["lore"].get(key)

    def start(self, key, on_done=None):
        d = self.story["dialogue"].get(key)
        if not d: return False
        self.lines = list(d); self.idx = 0; self.chars = 0.0; self.active = True; self.on_done = on_done
        return True

    @property
    def line(self):
        return self.lines[self.idx] if self.active else None

    def update(self, dt):
        if self.active:
            self.chars += self.speed * dt

    def visible_text(self):
        l = self.line
        return l["text"][:int(self.chars)] if l else ""

    def advance(self):
        """Returns True if dialogue continues."""
        if not self.active: return False
        full = len(self.line["text"])
        if self.chars < full:
            self.chars = full; return True
        self.idx += 1; self.chars = 0.0
        if self.idx >= len(self.lines):
            self.active = False
            cb, self.on_done = self.on_done, None
            if cb: cb()
            return False
        return True
