import os, sys, json, copy, tempfile
os.environ.setdefault("SDL_VIDEODRIVER", "dummy"); os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tools"))
import pygame
import pytest

pygame.init(); pygame.display.set_mode((480, 270))

from game.asset_manager import AssetManager
from game.room import Room
from game.input_manager import Inputs


@pytest.fixture(scope="session")
def assets():
    return AssetManager()


def base_level(**extra):
    d = {"id": 99, "chapter": 1, "name": "test", "bg": "ch1_alley_dusk", "size": [900, 270], "spawn": [40, 238],
         "exit": {"x": 860, "y": 238}, "solids": [[0, 238, 900, 32]], "plan": []}
    d.update(extra); return d


@pytest.fixture
def make_room(assets):
    def mk(**extra):
        return Room(base_level(**extra), assets)
    return mk


def run(room, n, **keys):
    ev = []
    for _ in range(n): ev += room.step(Inputs(**keys))
    return ev


def level_data(i):
    return json.load(open(os.path.join(ROOT, "data", "levels", f"level_{i:02d}.json"), encoding="utf-8"))
