from conftest import *
from game.collision import move_body, overlaps
from entities.entity import Body
from game import config


def test_lands_on_floor_without_tunnelling_at_max_fall():
    b = Body(100, 0, 12, 30); b.vy = config.MAX_FALL
    for _ in range(200):
        b.vy = config.MAX_FALL; move_body(b, [(0, 100, 400, 8)], [], 1 / 60)   # only 8px thick
        if b.on_ground: break
    assert b.on_ground and abs(b.y + b.h - 100) < 0.01


def test_wall_blocks_horizontal_motion():
    b = Body(10, 70, 12, 30); b.vx = 100
    for _ in range(120): move_body(b, [(0, 100, 400, 8), (100, 0, 16, 100)], [], 1 / 60)
    assert b.x + b.w <= 100.01 and b.vx == 0


def test_oneway_passes_from_below_and_lands_from_above():
    ow = [(0, 100, 200, 6)]
    b = Body(50, 112, 12, 30); b.vy = -300          # jump up through it
    for _ in range(40):
        b.vy += 900 / 60; move_body(b, [], ow, 1 / 60)
        if b.y + b.h < 100: break
    assert b.y + b.h < 100                          # passed through going up
    for _ in range(120):
        b.vy += 900 / 60; move_body(b, [], ow, 1 / 60)
    assert b.on_ground and abs(b.y + b.h - 100) < 0.01


def test_ceiling_stops_upward_motion():
    b = Body(50, 150, 12, 30); b.vy = -300
    move_body(b, [(0, 100, 200, 40)], [], 1 / 60)
    for _ in range(10): move_body(b, [(0, 100, 200, 40)], [], 1 / 60)
    assert b.y >= 140 and b.vy == 0


def test_overlap_helper():
    assert overlaps((0, 0, 10, 10), (5, 5, 10, 10)) and not overlaps((0, 0, 10, 10), (10, 0, 5, 5))
