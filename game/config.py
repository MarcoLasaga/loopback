"""Central configuration for LOOPBACK. Everything tunable lives here."""
import os, sys

TITLE = "LOOPBACK"
VERSION = "1.0.0"
VIRTUAL_W, VIRTUAL_H = 480, 270
FPS = 60
FIXED_DT = 1.0 / 60.0
TILE = 16


def _base_dir():
    if getattr(sys, "frozen", False):          # PyInstaller bundle
        return getattr(sys, "_MEIPASS", os.path.dirname(sys.executable))
    return os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


BASE_DIR = _base_dir()
ASSET_DIR = os.path.join(BASE_DIR, "assets")
DATA_DIR = os.path.join(BASE_DIR, "data")
LEVEL_DIR = os.path.join(DATA_DIR, "levels")


def save_dir():
    """Per-user writable folder (Windows: %APPDATA%\\LOOPBACK)."""
    root = os.environ.get("APPDATA") or os.path.join(os.path.expanduser("~"), ".local", "share")
    path = os.path.join(root, "LOOPBACK")
    try:
        os.makedirs(path, exist_ok=True)
        return path
    except OSError:
        fallback = os.path.join(BASE_DIR, "saves")
        os.makedirs(fallback, exist_ok=True)
        return fallback


# ---- player physics (px, seconds) -------------------------------------------------
PLAYER_W, PLAYER_H = 12, 30
MAX_SPEED = 100.0
GROUND_ACCEL = 950.0
GROUND_DECEL = 1400.0
AIR_ACCEL = 700.0
AIR_DECEL = 260.0
GRAVITY = 900.0
FALL_GRAVITY_MULT = 1.3
MAX_FALL = 420.0
JUMP_VELOCITY = -300.0
JUMP_CUT = 0.5
COYOTE_TIME = 0.10
JUMP_BUFFER = 0.12
RUN_ANIM_AFTER = 0.35
LAND_ANIM_TIME = 0.12

# ---- echoes ----------------------------------------------------------------------
MAX_ECHOES = 3                 # default per room; levels may override via "max_echoes"
MAX_RECORD_SECONDS = 90
ECHO_CREATE_STEPS = 24
INTERACT_REACH = 20

PERMISSIONS = {                # who may trigger what (enforced in Level.can_use)
    "plate": {"player", "echo"},
    "eswitch": {"player", "echo"},
    "switch": {"player"},
    "collectible": {"player"},
    "exit": {"player"},
    "mural": {"player", "echo"},
    "note": {"player"},
    "graffiti": {"player", "echo"},
    "ordinary_platform": {"player", "echo"},
}

CHAPTERS = {
    1: {"name": "FAMILIAR STREETS", "sub": "Back where it started.", "music": "ch1", "levels": [1, 2, 3, 4, 5]},
    2: {"name": "PAINTED MEMORIES", "sub": "Follow the paint.", "music": "ch2", "levels": [6, 7, 8, 9, 10]},
    3: {"name": "AFTER HOURS", "sub": "Eleven forty-seven.", "music": "ch3", "levels": [11, 12, 13, 14, 15]},
    4: {"name": "THE LAST WALL", "sub": "Every previous step.", "music": "ch4", "levels": [16, 17, 18, 19, 20]},
}
TOTAL_LEVELS = 20

# ---- palette (spec colours) --------------------------------------------------------
NAVY = (14, 18, 38)
CHARCOAL = (34, 36, 46)
CONCRETE = (120, 124, 134)
OFFWHITE = (226, 220, 204)
ORANGE = (214, 142, 70)
RUST = (170, 70, 56)
DESAT_BLUE = (84, 108, 148)
CYAN = (70, 230, 255)
PINK = (240, 120, 190)
PURPLE = (150, 100, 220)
GREEN = (90, 140, 96)
YELLOW = (250, 224, 60)
INK = (14, 12, 22)

DEFAULT_SETTINGS = {
    "master": 0.8, "music": 0.7, "sfx": 0.8,
    "fullscreen": False, "scale": 2, "integer_scaling": True, "screen_shake": True,
    "bindings": {
        "left": "a", "right": "d", "jump": "space", "interact": "e",
        "record": "r", "remove": "backspace", "reset": "t", "pause": "escape",
    },
}
