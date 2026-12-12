"""Safe JSON save system (atomic writes + rolling backup)."""
import json, os, copy, time
from . import config

DEFAULT_SAVE = {
    "version": 1,
    "completed": [],          # level ids
    "unlocked": 1,            # highest unlocked level id
    "current": 1,
    "collectibles": [],       # collected item ids
    "graffiti": [],           # discovered graffiti ids
    "milestones": [],         # story flags
    "best": {},               # level id -> {"time": s, "echoes": n}
    "played": False,
}


class SaveManager:
    def __init__(self, directory=None):
        self.dir = directory or config.save_dir()
        self.path = os.path.join(self.dir, "save.json")
        self.settings_path = os.path.join(self.dir, "settings.json")
        self.data = copy.deepcopy(DEFAULT_SAVE)
        self.settings = copy.deepcopy(config.DEFAULT_SETTINGS)
        self.load()
        self.load_settings()

    # -------- io helpers
    @staticmethod
    def _atomic_write(path, obj):
        tmp = path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(obj, f, indent=1)
            f.flush(); os.fsync(f.fileno())
        if os.path.exists(path):
            try:
                os.replace(path, path + ".bak")
            except OSError:
                pass
        os.replace(tmp, path)

    @staticmethod
    def _read(path):
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)

    def _load_with_backup(self, path):
        for p in (path, path + ".bak"):
            if os.path.exists(p):
                try:
                    return self._read(p)
                except (OSError, ValueError):
                    continue
        return None

    # -------- progress
    def load(self):
        raw = self._load_with_backup(self.path)
        if isinstance(raw, dict):
            d = copy.deepcopy(DEFAULT_SAVE); d.update({k: v for k, v in raw.items() if k in DEFAULT_SAVE})
            self.data = d

    def save(self):
        try:
            self._atomic_write(self.path, self.data)
            return True
        except OSError:
            return False

    def new_game(self):
        self.data = copy.deepcopy(DEFAULT_SAVE)
        self.data["played"] = True
        self.save()

    def has_progress(self):
        return bool(self.data.get("played")) or bool(self.data.get("completed"))

    def complete_level(self, level_id, seconds, echoes_used):
        d = self.data
        if level_id not in d["completed"]:
            d["completed"].append(level_id)
        d["unlocked"] = max(d["unlocked"], min(config.TOTAL_LEVELS, level_id + 1))
        d["current"] = min(config.TOTAL_LEVELS, level_id + 1) if level_id < config.TOTAL_LEVELS else level_id
        best = d["best"].get(str(level_id))
        if not best or seconds < best["time"]:
            d["best"][str(level_id)] = {"time": round(seconds, 1), "echoes": echoes_used}
        d["played"] = True
        self.save()

    def set_current(self, level_id):
        self.data["current"] = level_id; self.data["played"] = True; self.save()

    def add_item(self, key, value):
        lst = self.data[key]
        if value not in lst:
            lst.append(value); self.save(); return True
        return False

    def is_unlocked(self, level_id):
        return level_id <= self.data["unlocked"]

    def chapter_unlocked(self, chapter):
        return self.is_unlocked(config.CHAPTERS[chapter]["levels"][0])

    # -------- settings
    def load_settings(self):
        raw = self._load_with_backup(self.settings_path)
        if isinstance(raw, dict):
            for k, v in raw.items():
                if k == "bindings" and isinstance(v, dict):
                    self.settings["bindings"].update({a: b for a, b in v.items() if a in self.settings["bindings"]})
                elif k in self.settings:
                    self.settings[k] = v

    def save_settings(self):
        try:
            self._atomic_write(self.settings_path, self.settings); return True
        except OSError:
            return False
