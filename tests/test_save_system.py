import os, json, tempfile
from conftest import *
from game.save_manager import SaveManager


def test_new_game_and_progress_persist(tmp_path):
    s = SaveManager(str(tmp_path)); assert not s.has_progress()
    s.new_game(); s.complete_level(1, 42.0, 1); s.add_item("collectibles", "c1"); s.add_item("graffiti", "g1_kite")
    s2 = SaveManager(str(tmp_path))
    assert 1 in s2.data["completed"] and s2.data["unlocked"] == 2 and s2.data["current"] == 2
    assert "c1" in s2.data["collectibles"] and "g1_kite" in s2.data["graffiti"] and s2.has_progress()


def test_new_game_wipes_progress(tmp_path):
    s = SaveManager(str(tmp_path)); s.complete_level(3, 10, 0); s.new_game()
    assert s.data["completed"] == [] and s.data["unlocked"] == 1


def test_settings_persist(tmp_path):
    s = SaveManager(str(tmp_path)); s.settings["master"] = 0.3; s.settings["bindings"]["jump"] = "w"; s.save_settings()
    s2 = SaveManager(str(tmp_path)); assert s2.settings["master"] == 0.3 and s2.settings["bindings"]["jump"] == "w"


def test_corrupt_save_falls_back_to_backup(tmp_path):
    s = SaveManager(str(tmp_path)); s.complete_level(1, 5, 0); s.complete_level(2, 5, 0)      # second write creates .bak of the first
    open(s.path, "w").write("{ not json")
    s2 = SaveManager(str(tmp_path)); assert 1 in s2.data["completed"]


def test_unknown_or_garbage_files_do_not_crash(tmp_path):
    open(os.path.join(str(tmp_path), "save.json"), "w").write("[]")
    open(os.path.join(str(tmp_path), "settings.json"), "w").write("null")
    s = SaveManager(str(tmp_path)); assert s.data["unlocked"] == 1


def test_unlock_rules_and_best_times(tmp_path):
    s = SaveManager(str(tmp_path)); assert s.is_unlocked(1) and not s.is_unlocked(2)
    s.complete_level(1, 30.0, 1); s.complete_level(1, 20.0, 1); s.complete_level(1, 50.0, 3)
    assert s.is_unlocked(2) and s.data["best"]["1"]["time"] == 20.0
    assert not s.chapter_unlocked(2)
    for i in range(2, 6): s.complete_level(i, 5, 0)
    assert s.chapter_unlocked(2)


def test_no_temp_file_left_behind(tmp_path):
    s = SaveManager(str(tmp_path)); s.complete_level(1, 1, 0)
    assert not any(f.endswith(".tmp") for f in os.listdir(str(tmp_path)))
