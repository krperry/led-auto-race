"""The original race of lights, Mattel's Auto Race and its twin Ski Slalom.

No sound, picture or keys here. Three lanes of seven lights. You go from row
0 to row 6, and others come the other way. Ski Slalom is the same game upside
down. RESEARCH.md says where each number comes from.
"""
import random
from dataclasses import dataclass

from engine import TICK, Engine, ran_out

LANES, ROWS = 3, 7
READY, LIVE, OVER = "ready", "live", "over"
GEARS = 4
YOU = 2.68                   # seconds for one of your rows, in gear 1
THEY = 0.4                   # and for one of theirs
WAIT = (0.0, 1.2)            # how long they stand at the far end, in gear 1
LIMIT = 99


@dataclass(frozen=True)
class Rules:
    laps: int = 4
    others: int = 2          # how many come at a time


class Original(Engine):
    def __init__(self, rules: Rules = Rules(), seed: int = 0) -> None:
        super().__init__()
        self.rules, self.dice = rules, random.Random(seed)
        self.state, self.gear, self.lane, self.row = READY, 1, 1, 0
        self.lap, self.clock, self.hits = 0, 0.0, 0
        self.others: list[dict] = []
        self.pusher: dict | None = None  # who is pushing you back
        self.you_wait = YOU
        self.won = False

    # ---- what the player does --------------------------------------------
    def begin(self) -> None:
        if self.state != READY:
            return
        self.state = LIVE
        self.others = [self.newcomer() for _ in range(self.rules.others)]
        self.tell("start")

    def shift(self, way: int) -> None:
        gear = min(GEARS, max(1, self.gear + way))
        if self.state == READY and gear != 1:
            self.tell("first gear")
        elif gear == self.gear:
            self.tell("no gear", way)
        else:
            # What is left of each wait shrinks or grows with the speed.
            change = self.gear / gear
            self.gear = gear
            self.you_wait *= change
            for one in self.others:
                one["wait"] *= change
            self.tell("gear", gear)

    def steer(self, way: int) -> None:
        if self.state == OVER:
            return
        lane = self.lane + way
        if not 0 <= lane < LANES:
            self.tell("edge", way)
            return
        self.lane, self.pusher = lane, None
        self.tell("lane", lane)
        self.look()

    # ---- time ------------------------------------------------------------
    def tick(self) -> None:
        if self.state != LIVE:
            return
        self.clock += TICK
        if self.clock >= LIMIT + 1 - 1e-6:
            self.end(False)
            return
        for one in self.others:
            one["wait"] -= TICK
            if ran_out(one["wait"]):
                one["wait"] += THEY / self.gear
                self.come(one)
        if self.pusher is None:
            self.you_wait -= TICK
            if ran_out(self.you_wait):
                self.you_wait += YOU / self.gear
                self.go()

    def newcomer(self) -> dict:
        busy = [one["lane"] for one in self.others if one["row"] == ROWS - 1]
        lane = self.dice.choice([n for n in range(LANES) if n not in busy])
        return {"lane": lane, "row": ROWS - 1, "wait":
                (THEY + self.dice.uniform(*WAIT)) / self.gear}

    def come(self, one: dict) -> None:
        """One of the others moves a row toward the start."""
        pushing = one is self.pusher
        one["row"] -= 1
        if one["row"] < 0:
            if pushing:
                self.pusher = None
            place = self.others.index(one)
            self.others[place] = one = {"lane": -1, "row": -1, "wait": 9}
            self.others[place] = new = self.newcomer()
            self.tell("coming", new["lane"], place)
            return
        if pushing:
            self.row = one["row"]
            self.tell("pushed", self.row)
        self.tell("other", self.others.index(one), one["lane"], one["row"])
        self.look()

    def go(self) -> None:
        """You move a row forward."""
        if self.row == ROWS - 1:
            self.lap += 1
            self.row = 0
            if self.lap == self.rules.laps:
                self.end(True)
                return
            self.tell("lap", self.lap)
        else:
            self.row += 1
        self.tell("row", self.row)
        self.look()

    def look(self) -> None:
        """Is somebody on your light?"""
        if self.pusher:
            return
        for one in self.others:
            if (one["lane"], one["row"]) == (self.lane, self.row):
                self.pusher = one
                self.hits += 1
                self.you_wait = YOU / self.gear
                self.tell("crash", self.row)
                return

    def end(self, won: bool) -> None:
        self.state, self.won, self.pusher = OVER, won, None
        self.clock = min(self.clock, LIMIT)
        self.tell("game over", won)

    # ---- what the player can ask -----------------------------------------
    @property
    def seconds(self) -> int:
        """The two digits at the end of the track."""
        return int(self.clock)

    def ahead(self) -> list[tuple[int, int]]:
        """Lane and distance of the others that you have not passed."""
        return sorted((one["lane"], one["row"] - self.row)
                      for one in self.others if one["row"] >= self.row
                      and one is not self.pusher)
