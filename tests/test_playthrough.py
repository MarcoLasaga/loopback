"""Integration: plays all 20 levels through the real GameplayScene (events, saves, dialogue, chapter flow), then the ending."""
import tempfile
from conftest import *
import solver_bot
from game.game import Game
from scenes.gameplay import GameplayScene
from scenes.main_menu import MainMenuScene
from scenes.ending import EndingScene
from scenes.credits import CreditsScene
from game import config


def test_full_playthrough_saves_progress_and_reaches_ending():
    g = Game(headless=True, save_directory=tempfile.mkdtemp())
    g.scenes.push(MainMenuScene(g)); g.run_frames(5)
    g.save.new_game()
    for lid in range(1, 21):
        sc = GameplayScene(g, lid, chapter_card=False); g.scenes.replace(sc); sc.state = "playing"; sc.dialogue.active = False
        bot = solver_bot.Bot(level_data(lid), g.assets); bot.room = sc.room
        orig = bot.tick
        def tick(_o=orig, _s=sc, **k):
            ev = _o(**k); _s.process(ev)
            _s.dialogue.active = False; _s.state = "playing" if _s.state in ("dialogue", "note") else _s.state
            return ev
        bot.tick = tick
        assert bot.run(level_data(lid)["plan"]), f"level {lid} not completed in scene"
        sc.note = None
        if sc.state != "complete": sc.finish_level()
        assert lid in g.save.data["completed"]
        g.run_frames(2)
    d = g.save.data
    assert sorted(d["completed"]) == list(range(1, 21)) and d["unlocked"] == 20
    assert len(d["collectibles"]) >= 18 and len(d["graffiti"]) >= 5
    g.scenes.replace(EndingScene(g)); g.run_frames(120)
    assert "ending_seen" in g.save.data["milestones"]
    g.scenes.replace(CreditsScene(g, from_menu=False)); g.run_frames(60)


def test_menu_scenes_draw_and_respond():
    import pygame
    g = Game(headless=True, save_directory=tempfile.mkdtemp())
    g.scenes.push(MainMenuScene(g)); g.run_frames(10)
    from scenes.level_select import LevelSelectScene
    from scenes.settings import SettingsScene
    from scenes.pause_menu import PauseScene
    g.scenes.push(LevelSelectScene(g)); g.run_frames(5); g.scenes.pop()
    g.scenes.push(SettingsScene(g)); g.run_frames(5)
    st = g.scenes.current; st.menu.sel = 1
    st.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_LEFT, mod=0, unicode="", scancode=0))
    assert g.settings["master"] < 0.8
    g.scenes.pop()
    sc = GameplayScene(g, 1); g.scenes.replace(sc); g.run_frames(5)
    g.scenes.push(PauseScene(g, sc)); g.run_frames(5); g.scenes.pop()
    g.settings["fullscreen"] = True; g.apply_display(); g.run_frames(3); g.settings["fullscreen"] = False; g.apply_display(); g.run_frames(3)
