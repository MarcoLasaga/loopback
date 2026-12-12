from conftest import *
from game import config


def test_recording_starts_and_captures_every_step(make_room):
    r = make_room(); run(r, 3); ev = []
    r.toggle_record(ev); assert r.rec.active
    run(r, 30, right=True)
    assert len(r.rec.frames) == 30
    f = r.rec.frames[-1]
    assert len(f) == 7 and f[0] > r.rec.start_pos[0]


def test_recording_too_short_is_cancelled(make_room):
    r = make_room(); ev = []; r.toggle_record(ev); run(r, 5); r.toggle_record(ev)
    assert r.echo_sys.count == 0 and not r.rec.active


def test_player_returns_to_start_when_recording_ends(make_room):
    r = make_room(); run(r, 3); sx = r.player.x; ev = []
    r.toggle_record(ev); run(r, 60, right=True); assert r.player.x > sx + 30
    r.toggle_record(ev)
    assert abs(r.player.x - sx) < 0.01 and r.echo_sys.count == 1


def test_recording_can_be_cancelled_with_backspace(make_room):
    r = make_room(); ev = []; r.toggle_record(ev); run(r, 30); r.step(Inputs(remove=True))
    assert not r.rec.active and r.echo_sys.count == 0


def test_no_forced_countdown(make_room):
    r = make_room(); ev = []; r.toggle_record(ev); run(r, 600)     # 10 seconds idle
    assert r.rec.active and len(r.rec.frames) == 600


def test_interact_events_are_recorded_for_echo_switches(make_room):
    r = make_room(eswitches=[{"id": "e1", "x": 100, "y": 238, "time": 0}]); ev = []
    r.player.teleport(96, 208); run(r, 3)
    r.toggle_record(ev); run(r, 10); r.step(Inputs(interact=True)); run(r, 10)
    evs = [f[6] for f in r.rec.frames if f[6]]
    assert evs == [("e1",)]
