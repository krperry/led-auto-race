"""The original game, checked against its manual."""
import random

import pygame
import pytest
from helpers import heard, make_app, run_for

import handheld
import main
import shell
from classic import (LANES, LIMIT, LIVE, OVER, READY, ROWS, THEY, YOU,
                     Original, Rules)
from gamemenu import TYPE
from original import SPEED


def driving(seed=1, others=2, **more):
    game = Original(Rules(others=others, **more), seed)
    game.begin()
    game.take_events()
    return game


def lonely():
    game = driving()
    game.others = []
    return game


def careful(game, react=0.0):
    """Drive with open eyes. React is how long it takes to see something."""
    wait = 0.0
    while game.state != OVER:
        game.update(0.02)
        danger = {lane: away for lane, away in game.ahead() if away <= 3}
        if game.pusher:
            danger[game.lane] = 0
        wait = wait + 0.02 if game.lane in danger else 0.0
        if game.lane in danger and wait > react:
            ways = [way for way in (-1, 1) if 0 <= game.lane + way < LANES]
            game.steer(max(ways, key=lambda way: danger.get(
                game.lane + way, 9)))
            wait = 0.0


def test_the_start():
    game = Original()
    assert (game.state, game.lane, game.row, game.gear) == (READY, 1, 0, 1)
    game.update(5)
    assert game.clock == 0
    game.shift(1)                        # it only starts in the first gear
    assert game.gear == 1 and ("first gear",) in game.events


@pytest.mark.parametrize("gear", (1, 2, 3, 4))
def test_an_empty_track_takes_as_long_as_it_should(gear):
    game = lonely()
    for _ in range(gear - 1):
        game.shift(1)
    game.update(110)
    assert game.state == OVER and game.won
    assert game.clock == pytest.approx(4 * ROWS * YOU / gear, abs=0.3)


def test_the_ratings_of_the_manual_can_be_reached():
    """Gear 1 alone is the last class, and gear 4 can win the first."""
    assert 4 * ROWS * YOU >= 75
    assert 4 * ROWS * YOU / 4 < 30


def test_the_others_come_faster_in_a_higher_gear():
    for gear in (1, 4):
        game = driving(others=1)
        for _ in range(gear - 1):
            game.shift(1)
        one = game.others[0]
        game.lane = (one["lane"] + 1) % LANES
        one["wait"] = 0.01
        game.update(0.02 + 3 * THEY / gear)
        assert one["row"] == ROWS - 1 - 4


def test_a_crash_pushes_you_back_until_you_change_lanes():
    game = driving(others=1)
    game.row, game.lane = 4, 1
    game.others = [{"lane": 1, "row": 5, "wait": 0.01}]
    game.update(0.02)
    assert ("crash", 4) in game.events
    game.update(2 * THEY)
    assert game.row == 2 and game.hits == 1
    game.steer(1)
    game.update(THEY)
    assert game.row == 2 and game.pusher is None


def test_a_long_push_ends_at_the_start():
    game = driving(others=1)
    game.row, game.lane = 4, 1
    game.others = [{"lane": 1, "row": 5, "wait": 0.01}]
    game.update(6 * THEY)
    assert game.row == 0 and game.pusher is None


def test_the_time_ends_after_99_seconds():
    game = lonely()
    game.lap, game.clock = -9, LIMIT - 0.5
    game.update(2)
    assert game.state == OVER and not game.won and game.seconds == LIMIT


def test_one_lane_is_always_free():
    game = driving(3)
    game.lap = -99
    for _ in range(4000):
        game.update(0.02)
        assert len(game.others) == 2
        if game.state == OVER:
            break


def test_a_quick_driver_does_well_and_a_sleeper_does_not():
    times = []
    for seed in range(6):
        game = driving(seed)
        game.shift(1)
        careful(game, 0.15)
        times.append(game.seconds)
        assert game.won
    assert sum(times) / 6 < 55
    game = driving(2)
    game.update(120)
    assert game.hits >= 3


def test_the_same_presses_give_the_same_game():
    ends = []
    for step in (0.01, 0.05, 0.25):
        game, dice = driving(5), random.Random(5)
        for _ in range(100):
            game.steer(dice.choice((-1, 1)))
            for _ in range(round(0.5 / step)):
                game.update(step)
        ends.append((game.clock, game.lap, game.row, game.hits))
    assert ends[0] == ends[1] == ends[2]


# ---- the app ---------------------------------------------------------------
@pytest.fixture
def app(tmp_path):
    app = make_app(tmp_path)
    app.welcoming = False
    app.start_original(seed=2)
    return app


def test_play_starts_the_original_unless_extended_is_chosen(tmp_path):
    app = make_app(tmp_path)
    app.welcoming = False
    app.key(pygame.K_RETURN)
    assert app.original and app.game.rules == Rules()
    app.leave_game()
    app.chosen[TYPE] = main.EXTENDED
    app.actions()["Play"]()
    assert app.original is None and app.HINT == main.App.HINT


def test_the_options(app):
    app.chosen.update({handheld.OTHERS: "1", handheld.LAPS: "2",
                       SPEED: "half speed"})
    app.start_original()
    assert app.game.rules == Rules(2, 1) and not app.original.counts
    app.key(pygame.K_SPACE)
    run_for(app, 4)
    assert app.game.clock == pytest.approx(2, abs=0.02)


def test_asking_changes_nothing(app):
    for state in ("ready", "live"):
        before = app.board_view()
        for key in "sldg":
            app.key(ord(key))
            assert app.spoken[-1].endswith(".")
        assert app.board_view() == before
        app.key(pygame.K_SPACE)
    app.key(pygame.K_F1)
    assert "Left or Right Arrow" in app.tip


def test_without_the_added_sounds_only_those_of_the_handheld_are_left(app):
    app.chosen[shell.INDICATORS] = "off"
    made, really = set(), app.sound
    app.sound = lambda name, *a, **k: made.add(name) or really(name, *a, **k)
    app.key(pygame.K_SPACE)
    app.game.lap = 3
    said = len(app.spoken)
    run_for(app, 105, 0.05)
    assert app.game.state == OVER and len(app.spoken) == said
    assert {"running", "beep_once"} <= made
    assert made <= {"running", "beep_once", "victory_siren", "defeat"}


def test_a_blind_player_can_win(tmp_path):
    """Hear the lanes of the others, and step to a silent one in gear 2."""
    wins = 0
    for seed in range(4):
        app = make_app(tmp_path)
        app.welcoming = False
        app.draw = lambda: pytest.fail("no looking")
        app.start_original(seed=seed)
        app.key(pygame.K_SPACE)
        app.key(handheld.FASTER)
        lane, now, last, due = 1, 0.0, {}, None
        while app.game.state != OVER:
            app.played.clear()
            app.update(0.02)
            now += 0.02
            for _, _, where, away, _ in heard(app, "comes"):
                last[where] = (now, away)
            if heard(app, "watch_out") and due is None:
                due = now + 0.15         # it takes a moment to react
            if due and now >= due:
                due = None
                ways = [way for way in (-1, 1) if 0 <= lane + way < LANES]
                way = max(ways, key=lambda way: now - last.get(
                    lane + way, (-9, 0))[0])
                app.key(pygame.K_RIGHT if way > 0 else pygame.K_LEFT)
                lane += way
        wins += app.game.won and app.game.seconds < 75
    assert wins >= 3


def test_the_end_and_the_best_time(app):
    app.key(pygame.K_SPACE)
    app.game.others, app.game.lap, app.game.row = [], 3, ROWS - 1
    app.game.clock = 40
    run_for(app, 6)
    assert "A new best result!" in app.spoken[-1]
    assert handheld.RATINGS[1][1] in app.spoken[-1]
    assert app.records["original"] == 42
    app.draw()
    app.key(pygame.K_RETURN)
    assert app.page == "Main menu"
    app.open_page("High scores")
    assert "42 seconds" in " ".join(app.page_items())


def test_the_menu_stops_the_original_and_starts_it_again(app):
    app.key(pygame.K_SPACE)
    run_for(app, 1)
    app.key(pygame.K_ESCAPE)
    clock = app.game.clock
    run_for(app, 2)
    assert app.page == "Game menu" and app.game.clock == clock
    app.actions()[main.App.AGAIN[0]]()
    assert app.original and app.game.state == READY


def test_every_lesson_plays_and_the_picture_draws(app):
    app.key(pygame.K_SPACE)
    run_for(app, 3)
    app.draw()
    app.leave_game()
    app.open_page(shell.LEARN)
    for item in app.learn_items():
        app.play_item(item)
