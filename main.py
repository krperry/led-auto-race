"""LED Auto Race, for blind and sighted players. Run: uv run main.py"""
import pygame

import handheld
import shell
from game import (CAR, CRASH, CURVE_SPEED, HAZARD, LANES, LEVELS, LIVE, OVER,
                  READY, Game, Rules)
from original import (DRILLS, KIND, MORE, ORIGINAL, SPEED_OPTION,
                      OriginalFirst, lessons, newer, or_original)
from picture import Road
from shell import LEARN, ON_OFF, QUIZ, VOLUMES, Shell, plural

HELP = [
    "Drive as fast as you can on a road with four lanes, and do not hit "
    "anything. Reach each checkpoint before your time runs out.",
    "Press the Space bar to start. Hold Up Arrow to go faster and Down Arrow "
    "to brake. With neither, you keep your speed. Left and Right Arrow "
    "change lanes.",
    "Each lane has its own note, from low in lane 1 on the left to high in "
    "lane 4 on the right. You hear it when you change lanes, and in every "
    "car and hazard in that lane.",
    "A car is two honks. The quicker they repeat, the nearer it is. A car "
    "that you are not catching up with is one honk.",
    "A hazard is a rattle. It lies still, so you reach it much sooner than "
    "a car.",
    "Anything in your own lane growls as well. When you hear quick high "
    "beeps, you will hit it in less than a second. Change lanes or brake.",
    "A crash stops you for a moment, and the clock goes on. Then hold Up "
    "Arrow again. Nothing can hit you while you stand.",
    "Each car you pass is 10 points and each checkpoint is 100. In a race, "
    "every second left at the finish is 10 more.",
    "In the advanced race there are curves, and the road is wet. Three "
    "slides warn you: up for a curve to the right, down for one to the left. "
    f"Above {int(CURVE_SPEED)} miles an hour you slide to the outside.",
    "To ask: T for the traffic in each lane, S for the score, time and "
    "distance, L for your lane, V for your speed, and K for numbers. G "
    "changes the gear, if you turned gears on.",
    "Backspace says the last message again. Escape stops the game. F1 tells "
    "you what to do now.",
]
GUIDE = [
    "Start with Learn the sounds. Know the notes of the four lanes before "
    "you go on.",
    "Hazards on the road: they lie still. Drive slowly at first, about 50. "
    "When one growls, change lanes. There is no clock in practice.",
    "One car: catch up with it, change lanes, and pass it. The honks come "
    "quicker as you get near.",
    "Traffic: now there are many. Look for a lane that is silent. If there "
    "is none, brake a little and wait.",
    "Braking: a barrier closes all four lanes. Stop before it, as near as "
    "you can. The game tells you how near you were.",
]
LANE_NAMES = [f"lane {n + 1}" for n in range(LANES)]


class App(OriginalFirst, Shell):
    NAME = "LED Auto Race"
    VERSION = "1.1.0"                    # keep the same as pyproject.toml
    CHANNELS = {
        "motor": "Engine volume",
        "steer": "Steering volume",
        "steer row": "Steering volume",
        "other 0": "Traffic volume",
        "other 1": "Traffic volume",
        "danger": "Warning volume", "lane 0": "Traffic volume",
        "lane 1": "Traffic volume", "lane 2": "Traffic volume",
        "lane 3": "Traffic volume", "car": "Steering volume",
        "passed": "Passing volume", "road": "Curve volume",
        "engine": "Engine volume", "clock": "Clock volume",
        "arcade": "Score volume"}
    ALWAYS = ("arcade", "motor",)       # what the original sounds like
    VOLUME_LINES = ("Warning volume", "Traffic volume", "Steering volume",
                    "Passing volume", "Curve volume", "Engine volume",
                    "Clock volume", "Score volume")
    HANDHELD = handheld.Handheld
    KINDS = {ORIGINAL: "",
             "new, checkpoint race": "Checkpoint race",
             "new, easy": "Easy race",
             "new, endless run": "Endless run",
             "new, advanced": "Advanced race",
             "new, custom": "Start the custom race"}
    AGAIN = ("Start this race again",)
    OPTIONS = {
        KIND: (tuple(KINDS), ORIGINAL), **SPEED_OPTION,
        **handheld.OPTIONS,
        "Difficulty": (tuple(LEVELS), "standard"),
        "Length": (("3 checkpoints", "5 checkpoints", "10 checkpoints",
                    "until the time is up"), "5 checkpoints"),
        "Curves": (ON_OFF, "off"),
        "Wet road": (ON_OFF, "off"),
        "Gears": (("automatic", "low and high, with G"), "automatic"),
        "Warning volume": (VOLUMES, "80"),
        "Traffic volume": (VOLUMES, "100"),
        "Steering volume": (VOLUMES, "80"),
        "Passing volume": (VOLUMES, "40"),
        "Curve volume": (VOLUMES, "80"),
        "Engine volume": (VOLUMES, "20"),
        "Clock volume": (VOLUMES, "40"),
        "Score volume": (VOLUMES, "80")}
    PAGES = {
        "Main menu": ["Play", "Options", "High scores", "Settings", "Help"],
        "Options": [KIND, *SPEED_OPTION, *handheld.OPTIONS, MORE, DRILLS],
        MORE: [
            "Difficulty", "Length", "Curves", "Wet road", "Gears"],
        DRILLS: [
            "Hazards on the road", "One car", "Traffic", "Braking",
            "Practice guide"],
        "Help": [
            LEARN, QUIZ, "How to play", "How to play the new kinds",
            "Full help page", "About"],
        "Game menu": ["Go on with the game", "Start this race again",
                      "Settings", "Help", "Leave the game"]}
    TEXTS = {
        "How to play": handheld.HELP, "How to play the new kinds": HELP,
        "Practice guide": GUIDE,
        "About": [f"{NAME}, version {VERSION}. It plays like Mattel "
                  "Electronics Auto Race of 1976, made again from its "
                  "manual and a video, and has newer races too. It is "
                  "fan-made and is not connected with its makers. The "
                  "source code is at github.com/krperry/led-auto-race."]}
    RECORDS = {**handheld.RECORDS,
               "race": "Checkpoint race: {} points",
               "easy": "Easy race: {} points",
               "endless": "Endless run: {} points",
               "advanced": "Advanced race: {} points"}
    HINT = ("Left, Right: lanes   Up: faster   Down: brake   T: traffic   "
            "S: score   F1: help")
    game: Game | None

    def __init__(self, **more):
        self.held: list[int] = []        # arrow keys that are down
        self.radar = [0.0] * LANES       # until each lane is heard
        self.radar_gap = self.alarm = 0.0
        self.motor = None                # what the engine sounds like now
        self.record = ""
        self.restart = (Rules(), "", "")
        super().__init__(panel=Road, **more)

    # ---- starting --------------------------------------------------------
    def newer_actions(self):
        c = self.chosen
        length = c["Length"].split()[0]

        def practice(drill, words):
            return lambda: self.start(Rules("easy", 0, drill=drill), words)
        return {
            "Checkpoint race": lambda: self.start(
                Rules(), "Checkpoint race. ", "race"),
            "Easy race": lambda: self.start(
                Rules("easy"), "Easy race. ", "easy"),
            "Endless run": lambda: self.start(
                Rules(checkpoints=0), "Endless run. ", "endless"),
            "Advanced race": lambda: self.start(
                Rules(curves=True, wet=True),
                "Advanced race. The road is wet. ", "advanced"),
            "Start the custom race": lambda: self.start(Rules(
                c["Difficulty"], int(length) if length.isdigit() else 0,
                c["Curves"] == "on", c["Wet road"] == "on",
                c["Gears"] != "automatic"), "Custom race. "),
            "Hazards on the road": practice("hazards",
                                            "Hazards on the road. "),
            "One car": practice("one car", "One car. "),
            "Traffic": practice("traffic", "Traffic. "),
            "Braking": practice("braking", "Braking. "),
            "Start this race again": lambda: self.start(*self.restart)}

    @newer
    def start(self, rules, words="", record="", seed=None):
        self.restart = (rules, words, record)
        self.record, self.held, self.motor = record, [], None
        self.game = Game(rules, self.rng.randrange(10 ** 9) if seed is None
                         else seed)
        self.begin(f"{words}You are in lane 2. Press Space to start, and "
                   "hold Up Arrow.")

    def try_newer(self):
        self.start(Rules(), seed=1)
        self.game.begin()

    # ---- keys ------------------------------------------------------------
    @or_original
    def game_key(self, key):
        g = self.game
        ask = {pygame.K_s: self.score_text, pygame.K_l: self.lane_text,
               pygame.K_v: self.speed_text, pygame.K_t: self.traffic_text,
               pygame.K_k: self.numbers_text}
        if key in ask:
            self.say(ask[key]())
        elif g.state == OVER:
            if key in (pygame.K_RETURN, pygame.K_SPACE):
                self.leave_game()
        elif key in (pygame.K_LEFT, pygame.K_RIGHT, pygame.K_UP,
                     pygame.K_DOWN):
            if key not in self.held:
                self.held.append(key)
            self.use_keys()
        elif g.state == READY:
            if key in (pygame.K_RETURN, pygame.K_SPACE):
                self.be_quiet()
                g.begin()
        elif key == pygame.K_g:
            if g.rules.gears:
                g.shift()
            else:
                self.say("The gears are automatic.")
        self.show_events()

    @or_original
    def game_key_up(self, key):
        if key in self.held:
            self.held.remove(key)
            self.use_keys(pressed=False)
        self.show_events()

    def use_keys(self, pressed=True):
        """Tell the game which keys are down. The newest arrow counts."""
        self.game.pedals(pygame.K_UP in self.held, pygame.K_DOWN in self.held)
        sides = [key for key in self.held
                 if key in (pygame.K_LEFT, pygame.K_RIGHT)]
        way = 0 if not sides else -1 if sides[-1] == pygame.K_LEFT else 1
        if not pressed:
            self.game.way = way
        elif self.held[-1] in sides:
            self.game.steer(way)

    @or_original
    def let_go(self):
        self.held, self.motor = [], None
        if self.game:
            self.game.pedals(False, False)
            self.game.steer(0)
            self.game.tapped = 0

    # ---- time ------------------------------------------------------------
    @or_original
    def busy(self):
        return self.game is not None and self.game.state in (LIVE, CRASH)

    @or_original
    def advance(self, seconds):
        self.game.update(seconds)
        self.show_events()
        self.run_motor()
        if self.game.state in (LIVE, CRASH):
            self.listen_around(seconds)

    def run_motor(self):
        g = self.game
        now = (int(g.speed / 5), g.gear) if g.state == LIVE else None
        if now != self.motor:
            self.motor = now
            if now is None:
                self.channels["engine"].stop()
            else:
                self.play("engine", "engine", *now, loops=-1)

    def listen_around(self, seconds):
        """The nearest thing in each lane, and the warning."""
        g = self.game
        self.radar_gap -= seconds
        self.alarm -= seconds
        if g.danger and self.alarm <= 0:
            self.alarm = 0.22
            self.play("danger", "warning")
        # Your own lane goes first when two are due.
        for lane in sorted(range(LANES), key=lambda n: n != g.lane):
            self.radar[lane] -= seconds
            thing = g.nearest(lane)
            if thing is None or self.radar[lane] > 0 or self.radar_gap > 0:
                continue
            self.radar_gap = 0.07        # never two at the same moment
            self.radar[lane] = 0.2 + 0.07 * max(0.0, thing.away)
            yours = lane == g.lane
            if thing.kind == CAR:
                self.across(f"lane {lane}", "car", lane, yours,
                            g.pace(thing) > 0)
            else:
                self.across(f"lane {lane}", "hazard", lane, yours)

    def across(self, group, name, lane, *details):
        """A sound with the note of its lane, and on its side in stereo.

        The note is enough in mono, so there are no ticks to slow it down.
        """
        self.play(group, name, lane, *details,
                  side=0 if self.mono else lane - 1.5, reach=1.5)

    # ---- what happened ---------------------------------------------------
    @or_original
    def show_events(self):
        for kind, *details in self.game.take_events() if self.game else ():
            getattr(self, "on_" + kind.replace(" ", "_"))(*details)

    def on_start(self):
        self.message = "Go!"
        self.radar, self.alarm = [0.0] * LANES, 0.0
        self.play("arcade", "start")

    def on_lane(self, lane):
        self.across("car", "lane", lane)
        self.radar[lane] = min(self.radar[lane], 0.12)

    def on_edge(self, way):
        self.play("car", "edge")

    def on_gear(self, gear):
        self.play("car", "gear", gear)
        self.message = f"{'Low' if gear == 1 else 'High'} gear."

    def on_ahead(self, kind, lane):
        if self.game.nearest(lane) and self.game.nearest(lane).away > 11:
            self.radar[lane] = 0.0       # heard as soon as it is seen

    def on_passed(self, lane):
        self.across("passed", "passed", lane)

    def on_crash(self, kind):
        self.play("danger", "crash")
        self.message = ("You hit a car." if kind == CAR else
                        "You hit something on the road.")
        self.announce(0.5, self.message)

    def on_back(self, lane):
        self.across("car", "lane", lane)
        self.play("danger", "back")
        self.message = f"Go on. You are in lane {lane + 1}."

    def on_barrier(self):
        self.play("arcade", "barrier")

    def on_stopped(self, away):
        self.play("arcade", "stopped")
        self.announce(0.4, f"You stopped {away} squares away. The road is "
                      "open again.", needed=True)

    def on_curve_ahead(self, way):
        self.play("road", "curve_ahead", way)
        self.message = f"A curve to the {'right' if way > 0 else 'left'}."

    def on_curve(self, way):
        self.play("road", "curve", way)

    def on_curve_over(self):
        self.play("road", "curve_over")
        self.message = "The road is straight."

    def on_slide(self, lane):
        self.across("car", "skid", lane)

    def on_rough(self):
        self.play("car", "rough")

    def on_checkpoint(self, number, more):
        self.play("arcade", "checkpoint")
        self.announce(0.6, f"Checkpoint {number}. {more} more seconds.")

    def on_time(self, left):
        self.play("clock", "time_left")

    def on_game_over(self):
        g = self.game
        self.channels["engine"].stop()
        self.motor = None
        finished = g.why == "finish"
        self.play("arcade", "finish" if finished else "over")
        text = (f"You finished with {plural(int(g.clock), 'second')} left!"
                if finished else "Time is up.")
        text += (f" {plural(g.points, 'point')}, {g.miles:.1f} miles, "
                 f"{plural(g.tally.passed, 'car')} passed.")
        extra = self.keep_record(self.record, g.points) if self.record \
            else ""
        self.announce(1.4, f"{text}{extra} Press Enter for the menu.",
                      needed=True)

    # ---- words -----------------------------------------------------------
    def lane_text(self):
        return f"Lane {self.game.lane + 1}."

    def speed_text(self):
        g = self.game
        gear = ("" if not g.rules.gears else
                " Low gear." if g.gear == 1 else " High gear.")
        return f"{int(g.speed)} miles an hour.{gear}"

    def time_text(self):
        minutes, seconds = divmod(int(self.game.clock + 0.99), 60)
        left = [plural(minutes, "minute")] if minutes else []
        if seconds or not minutes:
            left.append(plural(seconds, "second"))
        return f"{' '.join(left)} left."

    def score_text(self):
        g = self.game
        if g.practice:
            return (f"{plural(g.tally.passed, 'car')} passed, "
                    f"{g.tally.crashes} "
                    f"{'crash' if g.tally.crashes == 1 else 'crashes'}.")
        if g.state == OVER:
            return f"{plural(g.points, 'point')}, {g.miles:.1f} miles."
        last = g.rules.checkpoints
        number = g.tally.checkpoints + 1
        name = ("The finish" if number == last else f"Checkpoint {number}"
                + (f" of {last}" if last else ""))
        return (f"{plural(g.points, 'point')}. {self.time_text()} {name} in "
                f"{g.to_checkpoint:.1f} miles.")

    def traffic_text(self):
        """The nearest thing in each lane, just as the picture shows it."""
        g, texts = self.game, []
        for lane in range(LANES):
            thing = g.nearest(lane)
            here = ", yours" if lane == g.lane else ""
            if thing is None:
                what = "clear"
            elif round(thing.away) <= 0:
                what = f"a {thing.kind} right beside you"
            else:
                what = f"a {thing.kind} in {round(thing.away)}"
            texts.append(f"Lane {lane + 1}{here}: {what}.")
        way = g.curve or g.curve_ahead
        if way:
            texts.append(f"{'In a curve' if g.curve else 'A curve ahead'} to "
                         f"the {'right' if way > 0 else 'left'}.")
        return " ".join(texts)

    def numbers_text(self):
        g = self.game
        return (f"{plural(g.tally.passed, 'car')} passed. Crashes: "
                f"{g.tally.crashes}. {g.miles:.1f} miles. Top speed "
                f"{int(g.tally.top)}.")

    @or_original
    def go_on_text(self):
        return ("Press Enter for the menu." if self.game.state == OVER
                else "Press Space to start, and hold Up Arrow.")

    @or_original
    def score_line(self):
        return f"{self.score_text()}   {self.lane_text()}"

    @or_original
    def prompt(self):
        g = self.game
        if g.state in (OVER, READY):
            return "Enter: menu" if g.state == OVER else "Space: start"
        if g.state == CRASH:
            return "Crash! Wait a moment"
        if g.danger:
            return "Change lanes or brake!"
        if g.curve and g.speed > CURVE_SPEED:
            return "Too fast for the curve!"
        return "Hold Up Arrow" if g.speed < 20 else ""

    @or_original
    def what_to_do(self):
        g = self.game
        if g.state == OVER:
            return "The race is over. Press Enter for the menu."
        if g.state == READY:
            return "Press the Space bar to start. Then hold Up Arrow."
        if g.rules.drill == "braking":
            return ("Drive with Up Arrow. When the barrier sounds, hold Down "
                    "Arrow until you stop.")
        return ("Hold Up Arrow to go faster. When something growls in your "
                "lane, change lanes with Left or Right Arrow, or brake with "
                "Down Arrow.")

    # ---- the sound lessons -----------------------------------------------
    @lessons
    def learn_items(self):
        """Every sound: its name, channel, maker, details and side."""
        def side(lane):
            return (0 if self.mono else lane - 1.5, 1.5)
        items = [(f"You go into {name}", "car", "lane", (n,), side(n))
                 for n, name in enumerate(LANE_NAMES)]
        items += [(f"A car in {name}", f"lane {n}", "car", (n, False, True),
                   side(n)) for n, name in enumerate(LANE_NAMES)]
        items += [(f"A hazard in {name}", f"lane {n}", HAZARD, (n, False),
                   side(n)) for n, name in enumerate(LANE_NAMES)]
        items += [
            ("A car in lane 2, and you are in lane 2", "lane 1", "car",
             (1, True, True), side(1)),
            ("A car in lane 3, and you are in lane 3", "lane 2", "car",
             (2, True, True), side(2)),
            ("A hazard in lane 2, and you are in lane 2", "lane 1", HAZARD,
             (1, True), side(1)),
            ("A car in lane 3 that you are not catching up with", "lane 2",
             "car", (2, False, False), side(2)),
            ("You will hit something", "danger", "warning", (), 0),
            ("You pass a car in lane 1", "passed", "passed", (0,), side(0)),
            ("You pass a car in lane 4", "passed", "passed", (3,), side(3)),
            ("A crash", "danger", "crash", (), 0),
            ("Your car starts again", "danger", "back", (), 0),
            ("No lane on that side", "car", "edge", (), 0),
            ("Your engine at 30", "engine", "engine", (6, 2), 0),
            ("Your engine at 100", "engine", "engine", (20, 2), 0),
            ("Low gear", "car", "gear", (1,), 0),
            ("High gear", "car", "gear", (2,), 0),
            ("A curve to the left is coming", "road", "curve_ahead", (-1,),
             0),
            ("A curve to the right is coming", "road", "curve_ahead", (1,),
             0),
            ("The curve to the left begins", "road", "curve", (-1,), 0),
            ("The curve to the right begins", "road", "curve", (1,), 0),
            ("The road is straight again", "road", "curve_over", (), 0),
            ("You slide outward into lane 4", "car", "skid", (3,), side(3)),
            ("The rough edge of the road", "car", "rough", (), 0),
            ("A barrier, in braking practice", "arcade", "barrier", (), 0),
            ("You stopped in time", "arcade", "stopped", (), 0),
            ("The clock: 20 and 10 seconds left, and the last 5", "clock",
             "time_left", (), 0),
            ("The race starts", "arcade", "start", (), 0),
            ("A checkpoint", "arcade", "checkpoint", (), 0),
            ("The finish", "arcade", "finish", (), 0),
            ("The time is up", "arcade", "over", (), 0)]
        return items

    # ---- picture ---------------------------------------------------------
    @or_original
    def board_view(self):
        g = self.game
        return (g.state, g.lane, int(g.speed), g.gear, g.points,
                tuple((t.kind, t.lane, round(t.away)) for t in g.things),
                int(g.clock + 0.99), round(g.miles, 1), g.danger, g.curve,
                g.curve_ahead, g.tally.checkpoints, g.tally.passed)

    @or_original
    def draw_board(self, surface):
        self.panel.draw(surface, self.game)


if __name__ == "__main__":
    shell.main(App)
