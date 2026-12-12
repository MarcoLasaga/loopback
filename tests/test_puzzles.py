from conftest import *
from game import config


def settle(r, n=3): run(r, n)


def test_pressure_plate_activates_for_player_and_door_opens(make_room):
    r = make_room(plates=[{"id": "p1", "x": 100, "y": 238, "w": 24}], doors=[{"id": "d1", "x": 300, "y": 158, "w": 16, "h": 80, "needs": ["p1"]}])
    r.player.teleport(104, 208); settle(r)
    assert r.level.plates[0].pressed and r.level.doors[0].open
    r.player.teleport(300 - 80, 208); settle(r)
    assert not r.level.doors[0].open


def test_closed_door_blocks_player(make_room):
    r = make_room(doors=[{"id": "d1", "x": 300, "y": 158, "w": 16, "h": 80, "needs": ["nope"]}], plates=[{"id": "nope", "x": 20, "y": 238}])
    r.player.teleport(250, 208); run(r, 120, right=True)
    assert r.player.x + 12 <= 300.01


def test_echo_holds_plate_after_finishing(make_room):
    r = make_room(plates=[{"id": "p1", "x": 140, "y": 238, "w": 24}], doors=[{"id": "d1", "x": 400, "y": 158, "w": 16, "h": 80, "needs": ["p1"]}])
    r.player.teleport(146, 208); run(r, 3)
    ev = []; r.toggle_record(ev); run(r, 40); r.toggle_record(ev)          # record standing on the plate
    r.player.teleport(300, 208)
    run(r, 600); assert r.level.doors[0].open and r.level.plates[0].pressed
    assert r.echoes[0].state == "HOLDING"


def test_all_plates_required_in_all_mode(make_room):
    r = make_room(plates=[{"id": "a", "x": 100, "y": 238}, {"id": "b", "x": 200, "y": 238}], doors=[{"id": "d", "x": 400, "y": 158, "w": 16, "h": 80, "needs": ["a", "b"]}])
    r.player.teleport(104, 208); settle(r); assert not r.level.doors[0].open


def test_echo_switch_timer_expires(make_room):
    r = make_room(eswitches=[{"id": "e1", "x": 100, "y": 238, "time": 1.0}], doors=[{"id": "d", "x": 400, "y": 158, "w": 16, "h": 80, "needs": ["e1"]}])
    r.player.teleport(96, 208); settle(r); r.step(Inputs(interact=True))
    assert r.level.doors[0].open
    run(r, 50); assert r.level.doors[0].open
    run(r, 20); assert not r.level.doors[0].open


def test_physical_switch_is_player_only(make_room):
    from systems.interaction_system import can_use
    assert can_use("player", "switch") and not can_use("echo", "switch")
    assert can_use("echo", "eswitch") and can_use("echo", "plate") and can_use("echo", "mural")
    assert not can_use("echo", "collectible") and not can_use("echo", "exit") and not can_use("echo", "note")


def test_mural_needs_every_zone_and_latches(make_room):
    r = make_room(murals=[{"id": "m", "zones": [[100, 238, 24], [200, 238, 24]], "art": "mural_three", "art_rev": "mural_three_rev", "x": 120, "y": 100, "latch": True}],
                  doors=[{"id": "d", "x": 400, "y": 158, "w": 16, "h": 80, "needs": ["m"], "latch": True}])
    r.player.teleport(104, 208); settle(r); assert not r.level.murals[0].complete
    # second occupant arrives via a hand-made echo recording
    from entities.echo import Recording
    r.echo_sys.add(Recording((204, 208), [(204.0, 208.0, 1, "idle", 0.0, True, None)] * 5))
    run(r, config.ECHO_CREATE_STEPS + 10); assert r.level.murals[0].complete and r.level.doors[0].open
    r.player.teleport(600, 208); run(r, 200); assert r.level.doors[0].open     # latched


def test_hazard_switches_off_with_plate_and_kills_player_otherwise(make_room):
    r = make_room(hazards=[{"id": "h", "x": 200, "y": 222, "w": 48, "h": 16, "off_when": ["p"]}], plates=[{"id": "p", "x": 40, "y": 238}])
    r.player.teleport(210, 208); ev = run(r, 3)
    assert r.deaths == 1
    r2 = make_room(hazards=[{"id": "h", "x": 200, "y": 222, "w": 48, "h": 16, "off_when": ["p"]}], plates=[{"id": "p", "x": 40, "y": 238}])
    from entities.echo import Recording
    r2.echo_sys.add(Recording((40, 208), [(40.0, 208.0, 1, "idle", 0.0, True, None)]))
    run(r2, 40); r2.player.teleport(210, 208); run(r2, 3); assert r2.deaths == 0


def test_elevator_needs_power_and_rider(make_room):
    r = make_room(solids=[[0, 238, 300, 32], [300, 262, 36, 8]], plates=[{"id": "p", "x": 40, "y": 238}],
                  elevators=[{"id": "el", "x": 300, "y0": 238, "y1": 130, "w": 36, "needs": ["p"]}])
    el = r.level.elevators[0]
    r.player.teleport(305, 208); run(r, 60); assert el.y == 238              # no power: stays down
    r.player.teleport(40, 208); run(r, 3)                                   # stand on the plate -> powered, but nobody riding
    assert el.y == 238
    r.player.teleport(310, 208); run(r, 3)
    # powered by an echo-like second occupant
    r.level.signals["p"] = True
    from entities.echo import Recording
    r.echo_sys.add(Recording((40, 208), [(40.0, 208.0, 1, "idle", 0.0, True, None)]))
    run(r, config.ECHO_CREATE_STEPS + 200)
    assert el.y < 150 and abs((r.player.y + 30) - el.y) < 2                # rider carried up


def test_bridge_appears_only_when_powered(make_room):
    r = make_room(solids=[[0, 238, 200, 32], [300, 238, 200, 32]], plates=[{"id": "p", "x": 40, "y": 238}], bridges=[{"id": "b", "x": 200, "y": 238, "w": 100, "needs": ["p"]}])
    r.player.teleport(250, 100); run(r, 100); assert r.deaths == 1          # fell through: bridge off
    r.player.teleport(40, 208); run(r, 5)                                  # stand on the plate
    assert r.level.bridges[0].active


def test_exit_completes_only_for_player_on_ground(make_room):
    r = make_room(exit={"x": 200, "y": 238}); r.player.teleport(190, 208); ev = run(r, 5)
    assert r.done and ("complete",) in ev
