import json, glob, os
import pytest
from conftest import *
import solver_bot, level_validator
from game import config
from game.level_manager import Level, load_level_data


def test_all_20_levels_load():
    for i in range(1, 21):
        lv = Level(load_level_data(i)); assert lv.id == i and lv.exits and lv.spawn


def test_validator_accepts_every_level():
    assert level_validator.validate_all() == []


def test_validator_catches_bad_data():
    d = level_data(2); d["doors"][0]["needs"] = ["ghost"]; d["spawn"] = [4000, 10]
    errs = level_validator.validate_level(d)
    assert any("unknown signal" in e for e in errs) and any("spawn" in e for e in errs)


def test_chapter_structure():
    for c, info in config.CHAPTERS.items():
        for lid in info["levels"]: assert level_data(lid)["chapter"] == c
    assert config.TOTAL_LEVELS == 20 and sum(len(i["levels"]) for i in config.CHAPTERS.values()) == 20


@pytest.mark.parametrize("lid", range(1, 21))
def test_level_is_solvable_by_bot_with_real_physics(lid, assets):
    ok, secs, why, bot = solver_bot.solve(level_data(lid), assets)
    assert ok, f"level {lid} unsolved: {why}"


@pytest.mark.parametrize("lid", [2, 3, 4, 5, 6, 7, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20])
def test_puzzle_levels_cannot_be_skipped_without_echoes(lid, assets):
    d = level_data(lid); d["plan"] = [t for t in d["plan"] if t[0] in ("to",) and not t[1].startswith(("plate", "zone", "eswitch"))]
    ok, secs, why, bot = solver_bot.solve(d, assets)
    assert not ok, f"level {lid} was completed without using any Echo"
