"""Rules of LED Auto Race. No sound, picture or keys here.

The road has four lanes, 0 to 3 from the left. Distances are in squares: you
are at 0, and you see as far as 12 squares ahead. Speeds are in miles an
hour, and MPH of them move you one square in a second.
"""
import random
from dataclasses import dataclass

from engine import TICK, Engine, ran_out

READY = "ready"
LIVE = "live"
CRASH = "crash"              # you stand still; the clock goes on
OVER = "over"

LANES, SIGHT = 4, 12
MPH = 20.0
MILE = 60                    # squares
CHECKPOINT = 3 * MILE
TOP = 120.0
SPEED_UP, BRAKE = 34.0, 75.0             # miles an hour, each second
STEER, WET_STEER = 0.2, 0.32             # from one lane change to the next
WET_BRAKE = 0.55
TOUCH = 0.7                  # nearer than this in your lane is a crash
CRASH_TIME = 1.6
BEHIND = -TOUCH              # you are past it
WARNING = 1.0                # seconds before you would hit something
LOW_TOP = 65.0               # the top speed in low gear
CURVE_SPEED = 75.0           # a faster car slides outward in a curve
SLIDE = 1.3                  # seconds between slides
PASS_POINTS, CHECK_POINTS, SECOND_POINTS = 10, 100, 10
CAR, HAZARD = "car", "hazard"


@dataclass(frozen=True)
class Level:
    slow: int                # the speeds of other cars
    fast: int
    gap: tuple[float, float]             # squares from one group to the next
    most: int                # cars side by side
    hazards: tuple[float, float]         # squares from one hazard to the next
    first: float             # seconds on the clock at the start
    more: float              # seconds for each checkpoint


LEVELS = {
    "easy": Level(35, 45, (9, 12), 1, (50, 90), 80, 60),
    "standard": Level(35, 55, (7, 10), 2, (35, 70), 70, 50),
    "challenging": Level(35, 65, (5, 8), 3, (25, 50), 60, 40)}


@dataclass(frozen=True)
class Rules:
    level: str = "standard"
    checkpoints: int = 5     # 0: go on until the time is up
    curves: bool = False
    wet: bool = False
    gears: bool = False
    drill: str = ""          # practice: hazards, one car, traffic, braking


@dataclass
class Thing:
    kind: str
    lane: int
    away: float              # squares ahead of you
    speed: float             # its own


@dataclass
class Tally:
    passed: int = 0
    crashes: int = 0
    checkpoints: int = 0
    top: float = 0.0


PLAN = 0.05                  # the planner looks this often, in seconds


def way_through(things: list[Thing], lane: int, speed: float,
                steer: float = 0.45) -> list[int] | None:
    """A way past all of these at this speed: the lane at each step.

    It plans for a driver who needs `steer` seconds before each lane change,
    also before the first. The rules allow faster ones. None: no way.
    """
    wait = round(steer / PLAN)
    # For each lane that can be reached: steps to wait, and the way there.
    ready: dict[int, tuple[int, tuple]] = {lane: (wait, ((), lane))}
    moves = [(t, (speed - t.speed) / MPH) for t in things]
    last = max([(t.away + 1) / pace for t, pace in moves if pace > 0.05],
               default=0.0)
    for number in range(1, int(min(last, 20) / PLAN) + 2):
        shut = {t.lane for t, pace in moves
                if abs(t.away - pace * number * PLAN) < TOUCH + 0.2}
        after: dict[int, tuple[int, tuple]] = {}
        for here, (left, way) in ready.items():
            nexts = [(here, max(0, left - 1))]
            if left == 0:
                nexts += [(here - 1, wait), (here + 1, wait)]
            for there, pause in nexts:
                if 0 <= there < LANES and there not in shut and (
                        there not in after or pause < after[there][0]):
                    after[there] = (pause, (way, there))
        ready = after
        if not ready:
            return None
    way = min(ready.values(), key=lambda item: item[0])[1]
    lanes = []
    while way:
        way, here = way
        lanes.append(here)
    return lanes[::-1]


class Game(Engine):
    def __init__(self, rules: Rules = Rules(), seed: int = 0) -> None:
        super().__init__()
        self.rules, self.level = rules, LEVELS[rules.level]
        self.dice = random.Random(seed)
        self.state = READY
        self.lane, self.speed, self.gear = 1, 0.0, 1 if rules.gears else 2
        self.far = 0.0                       # squares driven
        self.clock = self.level.first
        self.run = 0.0                       # seconds driven
        self.things: list[Thing] = []
        self.up = self.down = False
        self.way = 0                         # the arrow that is held
        self.tapped = 0
        self.steer_wait = self.crash_left = self.slide_wait = 0.0
        self.next_car = 6.0                  # squares, against the traffic
        self.next_hazard = self.dice.uniform(*self.level.hazards)
        self.tally = Tally()
        self.bonus = 0
        self.why = ""
        self.curve = 0                       # -1 left, 1 right
        self.curve_from, self.curve_to, self.curve_way = self.plan_curve(50)

    # ---- what is known ---------------------------------------------------
    @property
    def practice(self) -> bool:
        return bool(self.rules.drill)

    @property
    def points(self) -> int:
        return (self.tally.passed * PASS_POINTS + self.bonus
                + self.tally.checkpoints * CHECK_POINTS)

    @property
    def miles(self) -> float:
        return self.far / MILE

    @property
    def to_checkpoint(self) -> float:
        """Miles to the next checkpoint."""
        return ((self.tally.checkpoints + 1) * CHECKPOINT - self.far) / MILE

    def nearest(self, lane: int) -> Thing | None:
        """What is next in a lane, if it is in the picture."""
        ahead = [t for t in self.things
                 if t.lane == lane and -TOUCH < t.away <= SIGHT]
        return min(ahead, key=lambda t: t.away, default=None)

    def pace(self, thing: Thing) -> float:
        """Squares a second by which it comes nearer."""
        return (self.speed - thing.speed) / MPH

    @property
    def danger(self) -> bool:
        """Will you hit something in your lane very soon?"""
        thing = self.nearest(self.lane)
        if self.state != LIVE or thing is None or self.pace(thing) <= 0:
            return False
        return (thing.away - TOUCH) / self.pace(thing) < WARNING

    @property
    def curve_ahead(self) -> int:
        """A curve that is in the picture but not yet here."""
        if self.rules.curves and not self.curve \
                and 0 < self.curve_from - self.far <= SIGHT:
            return self.curve_way
        return 0

    # ---- the driver ------------------------------------------------------
    def begin(self) -> None:
        if self.state == READY:
            self.state = LIVE
            self.tell("start")

    def steer(self, way: int) -> None:
        """An arrow goes down (-1 or 1) or up (0)."""
        self.way = way
        if way and self.state == LIVE:
            self.tapped = way
            self.change_lane()

    def pedals(self, up: bool, down: bool) -> None:
        self.up, self.down = up, down

    def shift(self) -> None:
        if self.rules.gears and self.state == LIVE:
            self.gear = 3 - self.gear
            self.tell("gear", self.gear)

    def change_lane(self) -> None:
        way = self.tapped or self.way
        if not way or not ran_out(self.steer_wait) or self.state != LIVE:
            return
        self.tapped = 0
        if not 0 <= self.lane + way < LANES:
            self.steer_wait = 0.3
            self.tell("edge", way)
            return
        self.lane += way
        self.steer_wait = WET_STEER if self.rules.wet else STEER
        self.tell("lane", self.lane)
        self.touch()

    # ---- time ------------------------------------------------------------
    def tick(self) -> None:
        if self.state not in (LIVE, CRASH):
            return
        self.steer_wait -= TICK
        if self.state == LIVE:
            self.change_lane()
        if self.state == LIVE:
            self.change_speed()
        self.move()
        if self.state == LIVE:
            self.touch()
        elif self.state == CRASH:
            self.crash_left -= TICK
            if ran_out(self.crash_left):
                self.state = LIVE
                self.tell("back", self.lane)
        self.bend()
        self.send_things()
        self.run_clock()

    def change_speed(self) -> None:
        top = TOP if self.gear == 2 else LOW_TOP
        if self.down:
            grip = WET_BRAKE if self.rules.wet else 1.0
            self.speed = max(0.0, self.speed - BRAKE * grip * TICK)
        elif self.speed > top:           # shifted down: the engine brakes
            self.speed = max(top, self.speed - BRAKE / 2 * TICK)
        elif self.up:
            push = SPEED_UP * (1.25 - self.speed / TOP)
            if self.rules.gears:
                push *= 1.6 if self.gear == 1 else (
                    0.45 if self.speed < 45 else 1.0)
            self.speed = min(top, self.speed + push * TICK)
        self.tally.top = max(self.tally.top, self.speed)

    def move(self) -> None:
        self.far += self.speed / MPH * TICK
        for thing in list(self.things):
            thing.away -= self.pace(thing) * TICK
            if thing.away < BEHIND:
                self.things.remove(thing)
                if thing.kind == CAR:
                    self.tally.passed += 1
                    self.tell("passed", thing.lane)
            elif thing.away > SIGHT + 1.5:
                self.things.remove(thing)    # it drove away

    def touch(self) -> None:
        for thing in self.things:
            if thing.lane == self.lane and abs(thing.away) < TOUCH:
                break
        else:
            return
        if thing.kind == HAZARD:             # it is cleared off the road
            self.things = [t for t in self.things if t is not thing and not (
                self.rules.drill == "braking" and t.kind == HAZARD)]
        else:
            thing.away = TOUCH + 0.1         # it drives on
        self.speed, self.state = 0.0, CRASH
        self.crash_left, self.tapped = CRASH_TIME, 0
        self.gear = 1 if self.rules.gears else 2
        self.tally.crashes += 1
        self.tell("crash", thing.kind)

    def run_clock(self) -> None:
        self.run += TICK
        if self.practice:
            return
        before = self.clock
        self.clock = max(0.0, self.clock - TICK)
        if self.far >= (self.tally.checkpoints + 1) * CHECKPOINT:
            self.tally.checkpoints += 1      # before the time can run out
            number = self.tally.checkpoints
            if number == self.rules.checkpoints:
                self.bonus = int(self.clock) * SECOND_POINTS
                self.end("finish")
                return
            more = self.level.more
            if not self.rules.checkpoints:   # less and less time
                more = max(22.0, more - 2 * (number - 1))
            self.clock += more
            self.tell("checkpoint", number, int(more))
            return
        for mark in (20, 10, 5, 4, 3, 2, 1):
            if self.clock <= mark < before:
                self.tell("time", mark)
        if ran_out(self.clock):
            self.end("time")

    def end(self, why: str) -> None:
        self.state, self.why = OVER, why
        self.tell("game over")

    # ---- curves ----------------------------------------------------------
    def plan_curve(self, start: float) -> tuple[float, float, int]:
        begin = start + self.dice.uniform(30, 90)
        return begin, begin + self.dice.uniform(25, 45), self.dice.choice(
            (-1, 1))

    def bend(self) -> None:
        """In a curve a fast car slides to the outside."""
        if not self.rules.curves:
            return
        left = self.curve_from - self.far
        moved = self.speed / MPH * TICK
        if 0 < left <= SIGHT < left + moved:
            self.tell("curve ahead", self.curve_way)
        if not self.curve and left <= 0:
            self.curve, self.slide_wait = self.curve_way, SLIDE
            self.tell("curve", self.curve)
        if not self.curve:
            return
        if self.far >= self.curve_to:
            self.curve = 0
            self.curve_from, self.curve_to, self.curve_way = \
                self.plan_curve(self.far)
            self.tell("curve over")
            return
        if self.speed <= CURVE_SPEED or self.state != LIVE:
            self.slide_wait = SLIDE
            return
        self.slide_wait -= TICK
        if ran_out(self.slide_wait):
            self.slide_wait = SLIDE
            outside = self.lane - self.curve
            if 0 <= outside < LANES:
                self.lane = outside
                self.tell("slide", self.lane)
                self.touch()
            else:                            # the rough edge slows you
                self.speed *= 0.6
                self.tell("rough")

    # ---- traffic ---------------------------------------------------------
    def send_things(self) -> None:
        """Put cars and hazards on the road, just where the picture starts.

        Cars come by how far you get ahead of the traffic, and hazards by
        how far you drive.
        """
        drill = self.rules.drill
        if drill == "braking":
            self.send_gate()
            return
        near = self.curve or (self.rules.curves and
                              self.curve_from - self.far < SIGHT + 4)
        flow = (self.level.slow + self.level.fast) / 2
        if drill != "hazards":
            self.next_car -= max(0.0, self.speed - flow) / MPH * TICK
        if drill in ("", "hazards"):
            self.next_hazard -= self.speed / MPH * TICK
        if near:                             # curves are hard enough
            return
        if self.next_hazard <= 0:
            lanes = [lane for lane in range(LANES)
                     if not any(t.lane == lane for t in self.things)]
            self.next_hazard = 1.0           # try again soon
            if lanes and self.add([Thing(HAZARD, self.dice.choice(lanes),
                                         SIGHT, 0.0)]):
                self.next_hazard = (self.dice.uniform(12, 20) if drill else
                                    self.dice.uniform(*self.level.hazards))
        if self.next_car <= 0:
            self.next_car = 1.0
            if drill == "one car":
                if self.things:
                    return
                count = 1
            else:
                count = self.dice.randint(1, self.level.most)
            if self.add(self.group(count)):
                self.next_car = self.dice.uniform(*self.level.gap)

    def group(self, count: int) -> list[Thing]:
        """Cars side by side. None is slower than the one behind it."""
        cars = []
        for lane in self.dice.sample(range(LANES), count):
            there = [t for t in self.things if t.lane == lane]
            if any(t.away > SIGHT - 2.5 for t in there):
                continue
            least = max([self.level.slow, *(t.speed for t in there)])
            cars.append(Thing(CAR, lane, SIGHT, float(self.dice.randint(
                int(least), max(int(least), self.level.fast)))))
        return cars

    def add(self, new: list[Thing]) -> bool:
        """Add them, unless that would close the road."""
        if not new or way_through(self.things + new, self.lane,
                                  max(self.speed, 30.0)) is None:
            return False
        self.things += new
        for thing in new:
            self.tell("ahead", thing.kind, thing.lane)
        return True

    def send_gate(self) -> None:
        """The braking drill: a barrier across the whole road."""
        if self.things:
            if self.speed == 0 and self.state == LIVE:
                away = self.things[0].away
                self.things = []
                self.next_hazard = 18.0
                self.tell("stopped", round(away - TOUCH, 1))
            return
        self.next_hazard = min(self.next_hazard, 18.0)
        self.next_hazard -= self.speed / MPH * TICK
        if self.next_hazard <= 0 and self.speed > 0:
            self.next_hazard = 18.0
            self.things = [Thing(HAZARD, lane, SIGHT, 0.0)
                           for lane in range(LANES)]
            self.tell("barrier")
