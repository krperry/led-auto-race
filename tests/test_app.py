"""Keys, sounds and words of LED Auto Race."""
import random

import pygame
import pytest
from helpers import heard, make_app, run_for

import main
from game import CAR, CRASH, HAZARD, LANES, LIVE, OVER, READY, Rules, Thing


@pytest.fixture
def app(tmp_path):
    app = make_app(tmp_path)
    app.welcoming = False
    app.start(Rules(), seed=1)
    empty(app)
    return app


def empty(app):
    app.game.next_car = app.game.next_hazard = 1e9


def press(app, *keys):
    for key in keys:
        app.key(key)
        app.key_up(key)


def go(app, *things, speed=0.0, lane=1):
    press(app, pygame.K_SPACE)
    app.game.things, app.game.speed = list(things), speed
    app.game.lane = lane
    app.played.clear()


def test_a_race_by_keyboard(app):
    assert "Press Space to start" in app.spoken[-1]
    press(app, pygame.K_SPACE)
    assert app.game.state == LIVE
    app.key(pygame.K_UP)
    run_for(app, 2)
    speed = app.game.speed
    assert speed > 60
    press(app, pygame.K_RIGHT)           # Up is still held
    assert app.game.lane == 2 and heard(app, "lane") == [("car", "lane", 2)]
    run_for(app, 0.5)
    assert app.game.lane == 2 and app.game.speed > speed
    app.key_up(pygame.K_UP)
    app.key(pygame.K_DOWN)
    run_for(app, 3)
    assert app.game.speed == 0


def test_up_can_be_held_before_the_start(app):
    app.key(pygame.K_UP)
    assert app.game.state == READY
    press(app, pygame.K_SPACE)
    run_for(app, 1)
    assert app.game.speed > 20


def test_the_newest_arrow_counts(app):
    go(app, lane=1)
    app.key(pygame.K_LEFT)
    app.key(pygame.K_RIGHT)
    run_for(app, 1)
    assert app.game.lane == 3
    app.key_up(pygame.K_RIGHT)
    run_for(app, 1.5)
    assert app.game.lane == 0


def test_stopping_lets_go_of_the_keys(app):
    go(app, speed=50)
    app.key(pygame.K_UP)
    app.key(pygame.K_RIGHT)
    app.handle(pygame.event.Event(pygame.WINDOWFOCUSLOST))
    assert app.page == "Game menu"
    lane, clock = app.game.lane, app.game.clock
    run_for(app, 2)
    assert app.game.clock == clock
    app.key(pygame.K_ESCAPE)
    run_for(app, 5)
    assert app.game.lane == lane and app.game.speed == pytest.approx(
        50, abs=1)
    assert heard(app, "engine")[-1][2] == 10      # the motor is back


def test_gears_by_key(app):
    go(app)
    press(app, pygame.K_g)
    assert app.spoken[-1] == "The gears are automatic."
    app.start(Rules(gears=True), seed=1)
    go(app)
    press(app, pygame.K_g)
    assert app.game.gear == 2 and heard(app, "gear")
    app.key(pygame.K_v)
    assert app.spoken[-1] == "0 miles an hour. High gear."


def test_asking_never_changes_the_game(app):
    go(app, Thing(CAR, 0, 5.2, 40), Thing(HAZARD, 1, 9, 0),
       Thing(CAR, 3, 0.2, 60), speed=70)
    g = app.game
    g.far, g.clock, g.tally.passed = 90, 61, 4
    for key, words in (
            (pygame.K_s, "40 points. 1 minute 1 second left. Checkpoint 1 "
                         "of 5 in 1.5 miles."),
            (pygame.K_l, "Lane 2."), (pygame.K_v, "70 miles an hour."),
            (pygame.K_t, "Lane 1: a car in 5. Lane 2, yours: a hazard in 9. "
                         "Lane 3: clear. Lane 4: a car right beside you."),
            (pygame.K_k, "4 cars passed. Crashes: 0. 1.5 miles.")):
        before = app.board_view(), g.ticks
        app.key(key)
        assert app.spoken[-1].startswith(words)
        assert (app.board_view(), g.ticks) == before


# ---- sound tells what the picture tells ----------------------------------
def test_each_lane_is_heard_with_its_own_note(app):
    go(app, *[Thing(CAR, lane, 8, 60) for lane in range(3)],
       Thing(HAZARD, 3, 8, 60), speed=60)
    run_for(app, 3)
    assert {c[2:] for c in heard(app, "car")} == {
        (0, False, False), (1, True, False), (2, False, False)}
    assert {h[2:] for h in heard(app, "hazard")} == {(3, False)}


def test_nearer_things_are_heard_more_often(app):
    counts = []
    for away in (11, 6, 1.5):
        app.start(Rules(), seed=1)
        empty(app)
        go(app, Thing(CAR, 2, away, 60), speed=60)
        run_for(app, 6)
        counts.append(len(heard(app, "car")))
    assert counts[0] * 1.4 < counts[1] and counts[1] * 1.4 < counts[2]


def test_only_the_nearest_in_a_lane_and_only_what_is_in_sight(app):
    go(app, Thing(CAR, 2, 5, 60), Thing(HAZARD, 2, 9, 60),
       Thing(CAR, 0, 12.8, 60), speed=60)
    run_for(app, 2)
    assert not heard(app, "hazard")
    assert {c[2] for c in heard(app, "car")} == {2}
    app.key(pygame.K_t)
    assert "Lane 1: clear" in app.spoken[-1]


def test_a_new_car_is_heard_at_once(app):
    go(app, speed=100)
    app.radar = [5.0] * LANES
    app.game.add([Thing(CAR, 3, 12, 40)])
    run_for(app, 0.05)
    assert heard(app, "car") == [("lane 3", "car", 3, False, True)]


def test_the_warning_comes_before_the_crash(app):
    go(app, Thing(HAZARD, 1, 6, 0), speed=60)
    first = None
    for n in range(300):
        app.update(0.01)
        if first is None and heard(app, "warning"):
            first = n
        if app.game.state == CRASH:
            break
    assert 80 <= n - first <= 105
    assert heard(app, "crash")
    run_for(app, 1)
    assert "You hit something on the road." in app.spoken


def test_the_engine_follows_the_speed(app):
    go(app)
    app.key(pygame.K_UP)
    run_for(app, 9)
    steps = [e[2] for e in heard(app, "engine")]
    assert steps == list(range(steps[0], 25)) and len(steps) > 20


def test_all_four_lanes_differ_in_mono(app):
    app.chosen["Speakers"] = "mono"
    sides = []
    really = app.sound

    def listen(name, *details, **how):
        sides.append(how.get("side", 0))
        return really(name, *details, **how)
    app.sound = listen
    for lane in range(LANES):
        app.across("car", "lane", lane)
    assert set(sides) == {0}             # the note alone tells the lane
    for name, more in (("lane", [()]), ("passed", [()]), ("skid", [()]),
                       ("hazard", [(False,), (True,)]),
                       ("car", [(False, False), (False, True),
                                (True, False), (True, True)])):
        made = {pygame.sndarray.array(really(name, lane, *rest)).tobytes()
                for lane in range(LANES) for rest in more}
        assert len(made) == LANES * len(more), name


def test_notes_of_the_lanes_are_far_apart():
    from sounds import LANE_NOTES
    for low, high in zip(LANE_NOTES, LANE_NOTES[1:]):
        assert high / low > 1.5


def drive_by_ear(app, top):
    """Drive by the cues that ACCESSIBILITY.md describes, and no others.

    A driver who acts at most three times a second.
    """
    press(app, pygame.K_SPACE)
    last, gap = [-9.0] * LANES, [9.0] * LANES
    pace = [0.0] * LANES                 # squares a second, as a guess
    lane, wait, now, speed = 1, 0.0, 0.0, 0

    def away(n):
        """How far off the next thing in a lane sounds."""
        if not 0 <= n < LANES:
            return -1.0
        if now - last[n] > 1.2:
            return 20.0
        return max(0.0, (gap[n] - 0.22) / 0.07)

    def seconds(n):
        if away(n) < 0:
            return 0.0                   # there is no such lane
        return away(n) / pace[n] if away(n) < 20 and pace[n] > 0 else 9.0

    def worth(n, beyond):
        if away(n) < 1.7 or seconds(n) < 0.8:
            return 0.0
        return max(seconds(n), seconds(beyond) - 0.6)

    for _ in range(60000):
        if app.game.state == OVER:
            break
        app.update(0.01)
        now += 0.01
        wait -= 0.01
        alarm = False
        new = app.played[:]
        app.played.clear()
        for _, name, *details in new:
            if name in ("car", "hazard"):
                n = details[0]
                if now - last[n] > 0.19:
                    gap[n] = now - last[n]
                last[n] = now
                pace[n] = speed / 20 if name == "hazard" else (
                    max(0.5, (speed - 45) / 20) if details[2] else 0.0)
            elif name == "passed":
                last[details[0]] = -9.0
            elif name in ("lane", "skid"):
                lane = details[0]
            elif name == "engine":
                speed = details[0] * 5
            elif name == "warning":
                alarm = True
        if wait > 0:
            continue
        here = 0.5 if alarm else seconds(lane)
        slow = away(lane) < 5 and speed < 60
        if here < 2.5 or slow:
            left, right = worth(lane - 1, lane - 2), worth(lane + 1, lane + 2)
            if max(left, right) > (1.0 if slow else here + 0.4):
                press(app, pygame.K_LEFT if left > right else pygame.K_RIGHT)
                wait = 0.35
                continue
        if here < 1.3:
            app.key_up(pygame.K_UP)
            app.key(pygame.K_DOWN)
            wait = 0.3
        else:
            app.key_up(pygame.K_DOWN)
            (app.key if speed < top else app.key_up)(pygame.K_UP)
    return app.game


@pytest.mark.parametrize("level, top", [("easy", 85), ("standard", 90)])
def test_races_can_be_finished_by_ear_alone(tmp_path, level, top):
    finished = crashes = 0
    for seed in range(4):
        app = make_app(tmp_path)
        app.welcoming = False
        app.draw = lambda: pytest.fail("no looking")
        app.start(Rules(level), seed=seed)
        game = drive_by_ear(app, top)
        finished += game.why == "finish"
        crashes += game.tally.crashes
    assert finished == 4 and crashes <= 6


def test_sounds_and_speech_never_change_the_game(tmp_path):
    logs = []
    for choices in ({}, {"Speakers": "mono", "Announcements": "short"},
                    {"Sounds for blind players": "off"}):
        app = make_app(tmp_path)
        app.chosen.update(choices)
        app.welcoming, log, dice = False, [], random.Random(5)
        app.start(Rules(curves=True), seed=9)
        press(app, pygame.K_SPACE)
        app.key(pygame.K_UP)
        for _ in range(300):
            press(app, dice.choice((pygame.K_LEFT, pygame.K_RIGHT,
                                    pygame.K_t, pygame.K_s)))
            run_for(app, 0.2)
            log.append(app.board_view())
        logs.append(log)
    assert logs[0] == logs[1] == logs[2]


# ---- words and pages -----------------------------------------------------
def test_the_finish_and_the_high_score(app):
    app.start(Rules(), "", "race", seed=4)
    empty(app)
    go(app, speed=100)
    g = app.game
    g.far, g.tally.checkpoints, g.tally.passed = 899.5, 4, 30
    g.clock = 25.5
    run_for(app, 2)
    assert g.state == OVER and heard(app, "finish")
    assert app.spoken[-1] == (
        "You finished with 25 seconds left! 1050 points, 15.0 miles, 30 "
        "cars passed. A new high score! Press Enter for the menu.")
    assert app.records == {"race": 1050}
    app.draw()
    press(app, pygame.K_RETURN)
    assert app.page == "Main menu"


def test_the_time_is_up(app):
    go(app)
    app.game.clock = 0.05
    run_for(app, 2)
    assert app.spoken[-1].startswith("Time is up. 0 points")


def test_a_checkpoint_is_told(app):
    go(app, speed=100)
    app.game.far = 179.9
    run_for(app, 1)
    assert app.spoken[-1] == "Checkpoint 1. 50 more seconds."


def test_curves_are_heard_and_shown(app):
    app.start(Rules(curves=True), seed=1)
    empty(app)
    go(app, speed=100)
    app.game.curve_from, app.game.curve_to = 13, 40
    app.game.curve_way = -1
    run_for(app, 1)
    assert heard(app, "curve_ahead") == [("road", "curve_ahead", -1)]
    assert "A curve ahead to the left." in app.traffic_text()
    app.draw()
    run_for(app, 4)
    assert heard(app, "curve") and heard(app, "skid")


def test_every_kind_of_race_starts_and_draws(app):
    kinds = [*main.App.KINDS, *main.App.PAGES.get(main.DRILLS, [])]
    for kind in kinds:
        for line in ("Play" if kind in main.App.KINDS else kind,):
            app.chosen[main.KIND] = (kind if line == "Play" else
                                     main.ORIGINAL)
            if line in app.actions():
                app.leave_game()
                app.actions()[line]()
                assert app.page == "game", line
                press(app, pygame.K_SPACE)
                app.key(pygame.K_UP)
                run_for(app, 12)
                app.draw()
                app.key_up(pygame.K_UP)
