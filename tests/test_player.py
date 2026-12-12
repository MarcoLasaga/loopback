from conftest import *
from game import config


def test_accelerates_to_max_speed_and_stops(make_room):
    r = make_room(); run(r, 40, right=True)
    assert abs(r.player.vx - config.MAX_SPEED) < 0.01
    run(r, 30)
    assert r.player.vx == 0


def test_jump_height_is_reasonable(make_room):
    r = make_room(); run(r, 5)
    y0 = r.player.y; hi = y0
    r.step(Inputs(jump_pressed=True, jump_held=True))
    for _ in range(60):
        r.step(Inputs(jump_held=True)); hi = min(hi, r.player.y)
    assert 40 <= y0 - hi <= 55


def test_variable_jump_height(make_room):
    def jump(hold):
        r = make_room(); run(r, 5); y0 = r.player.y; hi = y0
        r.step(Inputs(jump_pressed=True, jump_held=True))
        for i in range(60):
            r.step(Inputs(jump_held=i < hold)); hi = min(hi, r.player.y)
        return y0 - hi
    assert jump(3) < jump(40) - 10


def test_coyote_time_allows_late_jump(make_room):
    r = make_room(solids=[[0, 238, 100, 32]], size=[900, 270]); run(r, 5)
    run(r, 60, right=True)                          # walk off the edge
    assert not r.player.on_ground
    # fell too far already; now test inside the window explicitly
    r2 = make_room(solids=[[0, 238, 100, 32]]); r2.player.teleport(95, 208); run(r2, 3)
    for _ in range(40):
        r2.step(Inputs(right=True))
        if not r2.player.on_ground: break
    r2.step(Inputs(right=True)); r2.step(Inputs(jump_pressed=True, jump_held=True, right=True))
    assert r2.player.vy < 0


def test_jump_buffer_fires_on_landing(make_room):
    r = make_room(); r.player.teleport(100, 200); run(r, 1)
    for _ in range(40):
        r.step(Inputs()); 
        if r.player.vy > 200: break
    r.step(Inputs(jump_pressed=True, jump_held=True))      # pressed slightly before landing
    jumped = False
    for _ in range(30):
        r.step(Inputs(jump_held=True))
        if r.player.vy < -200: jumped = True; break
    assert jumped


def test_falling_off_world_respawns(make_room):
    r = make_room(solids=[[0, 238, 100, 32]]); ev = run(r, 200, right=True)
    assert r.deaths >= 1 and r.player.y < 300          # died by falling and was put back on the level


def test_facing_direction(make_room):
    r = make_room(); run(r, 5, left=True); assert r.player.facing == -1
    run(r, 5, right=True); assert r.player.facing == 1


def test_interaction_state_and_animation_names(make_room):
    r = make_room(); seen = set()
    for i in range(240):
        r.step(Inputs(right=True, jump_pressed=(i == 100), jump_held=(i < 120 and i >= 100))); seen.add(r.player.anim)
    assert {"idle", "walk", "run", "jump_start"} & seen and "fall" in seen or "jump_apex" in seen
