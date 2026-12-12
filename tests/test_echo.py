from conftest import *
from game import config
from entities.echo import CREATED, PLAYING, HOLDING


def record_walk(room, steps=90, **keys):
    ev = []; room.toggle_record(ev); run(room, steps, **keys); room.toggle_record(ev)


def test_echo_lifecycle_created_playing_holding_removed(make_room):
    r = make_room(); record_walk(r, 60, right=True)
    e = r.echoes[0]; assert e.state == CREATED
    run(r, config.ECHO_CREATE_STEPS + 2); assert e.state == PLAYING
    run(r, 70); assert e.state == HOLDING
    r.step(Inputs(remove=True)); assert r.echo_sys.count == 0 and e.state == "REMOVED"


def test_playback_is_deterministic_and_matches_recording(make_room):
    r = make_room(); record_walk(r, 90, right=True)
    frames = r.echoes[0].rec.frames
    e = r.echoes[0]; run(r, config.ECHO_CREATE_STEPS)
    for i, fr in enumerate(frames):
        r.step(Inputs())
        assert (round(e.x, 2), round(e.y, 2)) == (fr[0], fr[1]), f"drift at step {i}"
    r.step(Inputs()); assert e.state == HOLDING
    fx, fy = frames[-1][0], frames[-1][1]
    run(r, 300); assert (round(e.x, 2), round(e.y, 2)) == (fx, fy)           # stays exactly in place


def test_two_runs_give_identical_echo_paths(make_room):
    def path():
        r = make_room(); record_walk(r, 80, right=True); e = r.echoes[0]; out = []
        for _ in range(200): r.step(Inputs()); out.append((e.x, e.y))
        return out
    assert path() == path()


def test_multiple_echoes_play_independently(make_room):
    r = make_room(); record_walk(r, 60, right=True); record_walk(r, 120, right=True)
    a, b = r.echoes
    assert a.id != b.id and len(a.rec) != len(b.rec)
    run(r, config.ECHO_CREATE_STEPS + 70); assert a.state == HOLDING and b.state == PLAYING
    run(r, 100); assert b.state == HOLDING and b.x > a.x


def test_echo_limit_is_enforced_and_communicated(make_room):
    r = make_room(max_echoes=2); record_walk(r, 30); record_walk(r, 30)
    ev = []; r.toggle_record(ev)
    assert not r.rec.active and r.echo_sys.count == 2
    assert any("LIMIT" in m[0] for m in r.messages) and ("sfx", "error") in ev


def test_default_limit_is_three(make_room):
    r = make_room(); assert r.echo_sys.max == config.MAX_ECHOES == 3


def test_remove_latest_removes_only_newest(make_room):
    r = make_room(); record_walk(r, 30); record_walk(r, 30); first = r.echoes[0]
    r.step(Inputs(remove=True)); assert r.echoes == [first]


def test_room_reset_clears_echoes(make_room):
    r = make_room(); record_walk(r, 30); assert r.echo_sys.count == 1
    r2 = make_room(); assert r2.echo_sys.count == 0           # reset == fresh Room (scene.restart_room reloads)


def test_echo_cannot_collect_or_use_exit_or_levers(make_room):
    r = make_room(collectibles=[{"id": "c1", "x": 300, "y": 238, "kind": "note", "lore": "c1"}],
                  switches=[{"id": "s1", "x": 200, "y": 238}], exit={"x": 400, "y": 238})
    # record the player walking through the collectible, the lever and the exit WITHOUT touching them with the player
    r.player.teleport(150, 208); run(r, 2)
    ev = []; r.toggle_record(ev); run(r, 3)
    # fake a recording that overlaps everything (the player never actually does)
    rec = r.rec; rec.frames = [(x, 208.0, 1, "idle", 0.0, True, ("s1",) if x == 200 else None) for x in range(150, 420, 2)]
    r.rec.active = True; r.toggle_record(ev)
    r.player.teleport(20, 208); run(r, 2)
    e = r.echoes[0]; run(r, config.ECHO_CREATE_STEPS + 160)
    assert not r.level.collectibles[0].taken, "echo collected an item"
    assert not r.level.switches[0].on, "echo pulled a player-only lever"
    assert not r.done, "echo opened the exit"


def test_hazard_removes_echo(make_room):
    r = make_room(hazards=[{"id": "h1", "x": 200, "y": 222, "w": 40, "h": 16}]); record_walk(r, 150, right=True)
    run(r, 400); assert r.echo_sys.count == 0
