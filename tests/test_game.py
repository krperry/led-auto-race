"""The rules of LED Auto Race, with no window, sound or real clock."""
import random

import pytest
from helpers import ROOT                                       # noqa: F401

from engine import TICK
from game import (CAR, CHECKPOINT, CRASH, CRASH_TIME, CURVE_SPEED, HAZARD,
                  LANES, LEVELS, LIVE, LOW_TOP, MPH, OVER, READY, SIGHT,
                  SLIDE, STEER, TOP, Game, Rules, Thing,
                  way_through)


def road(*things, speed=0.0, lane=1, **rules):
    """A race that is on, with only these things on the road."""
    game = Game(Rules(**rules), 7)
    game.begin()
    game.next_car = game.next_hazard = 1e9
    game.things, game.speed, game.lane = list(things), speed, lane
    game.take_events()
    return game


def kinds(game):
    return [event[0] for event in game.events]


# ---- driving -------------------------------------------------------------
def test_lanes_and_their_edges():
    game = road()
    for way, end in ((-1, 0), (1, LANES - 1)):
        for _ in range(6):
            game.steer(way)
            game.steer(0)
            game.update(0.5)
            assert 0 <= game.lane < LANES
        assert game.lane == end and ("edge", way) in game.events


def test_a_held_arrow_goes_on_and_quick_taps_are_kept():
    game = road()
    game.steer(1)
    game.update(STEER * 1.5)
    assert game.lane == 3
    game = road(lane=0)
    for _ in range(2):
        game.steer(1)
        game.steer(0)
    assert game.lane == 1                # the second tap waits
    game.update(1)
    assert game.lane == 2


def test_speeding_up_braking_and_keeping_your_speed():
    game = road()
    game.pedals(True, False)
    speeds = []
    for _ in range(12):
        game.update(1)
        speeds.append(game.speed)
    assert speeds == sorted(speeds) and speeds[-1] == TOP
    assert speeds[1] - speeds[0] > speeds[5] - speeds[4]
    game.pedals(False, False)
    game.update(1)
    assert game.speed == TOP
    game.pedals(True, True)              # the brake is stronger
    game.update(1)
    assert game.speed == pytest.approx(TOP - 75)
    game.update(3)
    assert game.speed == 0


def test_a_wet_road_brakes_and_steers_more_slowly():
    dry, wet = road(speed=100), road(speed=100, wet=True)
    for game in (dry, wet):
        game.pedals(False, True)
        game.steer(-1)
        game.steer(1)
        game.update(0.25)
    assert wet.speed > dry.speed
    assert dry.lane == 1 and wet.lane == 0


def test_gears():
    game = road(gears=True)
    game.pedals(True, False)
    game.update(8)
    assert game.gear == 1 and game.speed == LOW_TOP
    high = road(gears=True)
    high.shift()
    high.pedals(True, False)
    low = road(gears=True)
    low.pedals(True, False)
    high.update(1)
    low.update(1)
    assert low.speed > high.speed
    game.shift()
    game.update(8)
    assert game.speed == TOP
    game.shift()
    game.update(3)
    assert game.speed == LOW_TOP
    automatic = road()
    automatic.shift()
    assert automatic.gear == 2 and not automatic.events


def test_nothing_happens_before_the_start():
    game = Game(Rules(), 1)
    game.pedals(True, False)
    game.steer(1)
    game.update(5)
    assert game.state == READY and game.lane == 1 and game.far == 0
    assert game.clock == LEVELS["standard"].first and not game.events


# ---- things on the road --------------------------------------------------
@pytest.mark.parametrize("mine, theirs, change", [
    (80, 40, -2), (80, 0, -4), (40, 40, 0), (20, 60, 2)])
def test_things_come_at_their_relative_speed(mine, theirs, change):
    thing = Thing(CAR, 3, 8.0, theirs)
    game = road(thing, speed=mine)
    game.update(1)
    assert thing.away == pytest.approx(8 + change)
    assert game.far == pytest.approx(mine / MPH)


def test_passing_a_car():
    game = road(Thing(CAR, 2, 1.0, 40), speed=100)
    game.update(1)
    assert ("passed", 2) in game.events and not game.things
    assert game.points == 10
    game = road(Thing(HAZARD, 2, 1.0, 0), speed=100)
    game.update(1)
    assert game.points == 0 and not game.things


def test_a_faster_car_drives_out_of_sight():
    game = road(Thing(CAR, 2, 11.0, 60), speed=0)
    game.update(1)
    assert not game.things and game.points == 0


def test_a_crash_costs_speed_and_time_but_not_the_race():
    game = road(Thing(CAR, 1, 3.0, 40), Thing(CAR, 2, 5, 40), speed=100)
    game.update(1)
    assert game.state == CRASH and game.speed == 0
    assert ("crash", CAR) in game.events
    clock = game.clock
    game.pedals(True, False)
    game.steer(1)
    game.update(CRASH_TIME / 2)
    assert game.speed == 0 and game.lane == 1 and game.clock < clock
    game.update(CRASH_TIME)
    assert game.state == LIVE and game.speed > 0
    assert ("back", 1) in game.events and game.tally.crashes == 1


def test_a_hazard_you_hit_is_cleared_away():
    game = road(Thing(HAZARD, 1, 1.0, 0), speed=60)
    game.pedals(True, False)
    game.update(10)
    assert game.tally.crashes == 1 and not game.things


def test_steering_into_a_car_beside_you_is_a_crash():
    game = road(Thing(CAR, 2, 0.3, 50), speed=50)
    game.steer(1)
    assert game.state == CRASH


def test_nothing_can_hit_you_while_you_stand_or_from_behind():
    dice = random.Random(3)
    for seed in range(20):
        game = Game(Rules("challenging"), seed)
        game.begin()
        game.pedals(True, False)
        for _ in range(3000):
            game.update(TICK)
            if game.state == LIVE and dice.random() < 0.004:
                game.speed = 0.0
                game.pedals(False, True)
                crashes = game.tally.crashes
                game.update(2)
                assert game.tally.crashes == crashes
                game.pedals(True, False)


def test_braking_behind_a_car_avoids_it():
    game = road(Thing(CAR, 1, 6.0, 40), speed=100)
    game.pedals(False, True)
    game.update(0.9)
    game.pedals(False, False)
    assert game.speed < 40
    game.update(3)
    assert game.state == LIVE and game.tally.crashes == 0


def test_danger_is_told_only_for_your_lane_and_only_when_near():
    assert road(Thing(CAR, 1, 2.0, 40), speed=100).danger
    assert not road(Thing(CAR, 2, 2.0, 40), speed=100).danger
    assert not road(Thing(CAR, 1, 9.0, 40), speed=100).danger
    assert not road(Thing(CAR, 1, 2.0, 100), speed=100).danger


# ---- traffic -------------------------------------------------------------
def test_the_planner_knows_open_and_closed_roads():
    wall = [Thing(HAZARD, lane, 8.0, 0) for lane in range(4)]
    assert way_through(wall, 1, 80) is None
    assert way_through(wall, 1, 0)
    way = way_through(wall[:3], 1, 80)
    assert way[0] == 1 and way[-1] == 3
    assert max(abs(b - a) for a, b in zip(way, way[1:])) == 1
    assert way_through([Thing(HAZARD, n, 2.0, 0) for n in range(3)],
                       0, 100) is None
    assert way_through([], 0, 100)


@pytest.mark.parametrize("name", LEVELS)
@pytest.mark.parametrize("speed", [55, 80, 105])
def test_there_is_always_a_way_through_at_a_steady_speed(name, speed):
    """A driver who follows the planner's way never crashes."""
    for seed in range(4):
        game = Game(Rules(name, 0), seed)
        game.begin()
        game.clock, way, step = 1e9, [], 0
        for _ in range(9000):
            game.speed = float(speed)
            game.update(TICK)
            assert game.state == LIVE, (seed, game.run)
            if "ahead" in [e[0] for e in game.take_events()]:
                way = way_through(game.things, game.lane, speed)
                assert way, (seed, game.run)
                step = 0
            step += 1
            planned = way[min(len(way) - 1, step // 5)] if way else game.lane
            if planned != game.lane:
                game.steer(planned - game.lane)
                game.steer(0)
        assert game.tally.passed > 10 or speed < 60


def test_cars_never_drive_through_each_other_or_a_hazard():
    for seed in range(6):
        game = Game(Rules("challenging", 0), seed)
        game.begin()
        game.clock, dice = 1e9, random.Random(seed)
        for _ in range(9000):
            if game.ticks % 150 == 0:
                game.speed = dice.choice((30.0, 60.0, 90.0, 115.0))
            game.update(TICK)
            for lane in range(LANES):
                there = sorted(t.away for t in game.things
                               if t.lane == lane)
                if game.state == LIVE and game.tally.crashes == 0:
                    assert all(b - a > 1 for a, b in zip(there, there[1:]))


def test_things_appear_only_at_the_edge_of_the_picture():
    game = Game(Rules("challenging"), 2)
    game.begin()
    game.pedals(True, False)
    before = set()
    for _ in range(5000):
        game.update(TICK)
        now = {id(t) for t in game.things}
        for thing in game.things:
            if id(thing) not in before:
                assert thing.away == SIGHT
        before = now


def test_harder_levels_have_more_traffic_and_less_time():
    levels = [LEVELS[n] for n in ("easy", "standard", "challenging")]
    assert [v.most for v in levels] == [1, 2, 3]
    for key in (lambda v: v.gap[0], lambda v: v.first, lambda v: v.more):
        assert [key(v) for v in levels] == sorted(map(key, levels),
                                                  reverse=True)


# ---- clock, checkpoints and the finish -----------------------------------
def test_checkpoints_give_time_and_points():
    game = road(speed=100)
    game.far, game.clock = CHECKPOINT - 1, 9.5
    game.update(0.3)
    assert ("checkpoint", 1, 50) in game.events
    assert game.clock == pytest.approx(59.2) and game.points == 100
    assert game.to_checkpoint == pytest.approx(3, abs=0.05)


def test_the_finish_counts_the_seconds_left():
    game = road(speed=100, checkpoints=2)
    game.tally.checkpoints = 1
    game.far, game.clock = 2 * CHECKPOINT - 0.5, 30.6
    game.update(0.5)
    assert game.state == OVER and game.why == "finish"
    assert game.points == 200 + 30 * 10


def test_a_checkpoint_at_the_last_moment_counts():
    game = road(speed=100)
    game.far, game.clock = CHECKPOINT - 0.01, TICK
    game.update(TICK)
    assert game.state == LIVE and game.clock > 40


def test_the_time_runs_out_with_warnings():
    game = road()
    game.clock = 21
    game.update(22)
    assert [e[1] for e in game.events if e[0] == "time"] == [
        20, 10, 5, 4, 3, 2, 1]
    assert game.state == OVER and game.why == "time"


def test_an_endless_run_gives_less_and_less_time():
    game, more = road(checkpoints=0), []
    for number in range(1, 20):
        game.far = number * CHECKPOINT
        game.update(TICK)
        more += [e[2] for e in game.take_events() if e[0] == "checkpoint"]
    assert more[:3] == [50, 48, 46] and more[-1] == 22 and len(more) == 19


# ---- curves --------------------------------------------------------------
def test_a_curve_is_announced_and_pushes_fast_cars_outward():
    for speed, lanes in ((CURVE_SPEED, 1), (100, 0)):
        game = road(speed=speed, curves=True)
        game.curve_from, game.curve_to, game.curve_way = 13, 60, 1
        game.update(1.0)
        assert ("curve ahead", 1) in game.events and game.curve_ahead == 1
        while not game.curve:
            game.update(TICK)
        game.update(SLIDE + 0.05)
        assert game.lane == lanes
    game.update(SLIDE + 0.05)            # there is no lane farther out
    assert ("rough",) in game.events and game.speed < 75
    game.far = 60
    game.update(TICK)
    assert not game.curve and ("curve over",) in game.events


def test_no_curves_unless_asked_for():
    game = road(speed=100)
    game.update(60)
    assert not any("curve" in kind for kind in kinds(game))


# ---- practice ------------------------------------------------------------
@pytest.mark.parametrize("drill, kind", [
    ("hazards", {HAZARD}), ("one car", {CAR}), ("traffic", {CAR})])
def test_what_each_practice_sends(drill, kind):
    game, seen, most = Game(Rules("easy", 0, drill=drill), 3), set(), 0
    game.begin()
    game.pedals(True, False)
    for _ in range(12000):
        game.update(TICK)
        seen |= {t.kind for t in game.things}
        most = max(most, len(game.things))
    assert seen == kind and game.state in (LIVE, CRASH)
    assert (most == 1) == (drill == "one car")


def test_braking_practice():
    game = Game(Rules("easy", 0, drill="braking"), 3)
    game.begin()
    game.pedals(True, False)
    while not game.things:
        game.update(TICK)
    assert {t.lane for t in game.things} == set(range(LANES))
    while game.things and game.things[0].away > 6:
        game.update(TICK)
    game.pedals(False, True)
    game.update(3)
    stops = [e for e in game.events if e[0] == "stopped"]
    assert len(stops) == 1 and 0 < stops[0][1] < 5.3
    assert game.tally.crashes == 0
    game.pedals(True, False)             # and once without braking
    game.update(12)
    assert game.tally.crashes >= 1 and len(game.things) in (0, 4)


def test_the_same_seed_and_presses_give_the_same_race():
    def play(seed, step):
        game = Game(Rules(curves=True, wet=True), seed)
        log, dice = [], random.Random(1)
        game.begin()
        for _ in range(300):
            game.pedals(dice.random() < 0.8, dice.random() < 0.1)
            game.steer(dice.choice((-1, 0, 0, 1)))
            for _ in range(round(0.3 / step)):
                game.update(step)
            log += game.take_events()
        return log, game.lane, game.points, game.far, game.clock
    assert play(4, 0.01) == play(4, 0.05) == play(4, 0.002)
    assert play(4, 0.01) != play(5, 0.01)
