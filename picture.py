"""Draws the road, the cars and the counters."""
import pygame

import classic
from game import (CAR, CRASH, CURVE_SPEED, LANES, SIGHT, TOP, Game)
from panel import BLACK, RED, WHITE, YELLOW, Panel

CYAN, ORANGE = (90, 200, 255), (255, 150, 40)
LEFT, WIDE, BOTTOM, HIGH = 435, 110, 650, 40     # lane 1, and one square


def spot(lane: float, away: float) -> tuple[int, int]:
    return round(LEFT + lane * WIDE), round(BOTTOM - away * HIGH)


class Road(Panel):
    CASE = (26, 58, 92)
    TRIM = (150, 200, 240)

    def draw(self, surface, game: Game) -> None:
        if not game.practice:
            left = int(game.clock + 0.99)
            self.window(surface, (300, 24), "TIME",
                        f"{left // 60}:{left % 60:02d}")
        self.window(surface, (600, 24), "SPEED", f"{int(game.speed):3d}")
        self.window(surface, (900, 24), "SCORE", f"{game.points:4d}")
        self.road(surface, game)
        for thing in game.things:
            away = round(thing.away)
            if not 0 <= away <= SIGHT:
                continue
            if thing.kind == CAR:
                self.light(surface, spot(thing.lane, away), "square", RED,
                           17)
            else:
                self.light(surface, spot(thing.lane, away), "cross", ORANGE,
                           17)
        me = spot(game.lane, 0)
        if game.state == CRASH:
            self.light(surface, me, "open diamond", YELLOW, 20)
            self.text(surface, "CRASH", (me[0], me[1] + 32), 18)
        else:
            self.light(surface, me, "up", CYAN, 20)
        if game.danger:
            pygame.draw.circle(surface, YELLOW, me, 30, 3)
        self.gauges(surface, game)

    def road(self, surface, game) -> None:
        for lane in range(LANES):
            for away in range(SIGHT + 1):
                self.light(surface, spot(lane, away), "off")
            self.text(surface, str(lane + 1), (spot(lane, 0)[0] + 38,
                                               BOTTOM + 22), 16)
        for side in range(LANES + 1):
            x = LEFT + round((side - 0.5) * WIDE)
            edge = side in (0, LANES)
            pygame.draw.line(surface, WHITE if edge else (90, 90, 90),
                             (x, 146), (x, BOTTOM + 34), 4 if edge else 1)
        way = game.curve or game.curve_ahead
        if way:
            x = 860 if way > 0 else 340
            for i in range(3):
                self.light(surface, (x, 220 + 60 * i), "right" if way > 0
                           else "left", YELLOW, 18)
            self.text(surface, "CURVE" if game.curve else "AHEAD",
                      (x, 385), 20, YELLOW)

    def gauges(self, surface, game) -> None:
        marks = (int(CURVE_SPEED / 10) - 1,) if game.rules.curves else ()
        self.bar(surface, (150, 190, 60, 460), int(game.speed / 10),
                 int(TOP / 10), marks, "SPEED")
        lines = [("MILES", f"{game.miles:.1f}")]
        if not game.practice:
            last = game.rules.checkpoints
            lines.append(("CHECKPOINTS", f"{game.tally.checkpoints}"
                          + (f" of {last}" if last else "")))
            lines.append(("NEXT ONE IN", f"{game.to_checkpoint:.1f}"))
        lines.append(("PASSED", str(game.tally.passed)))
        if game.rules.gears:
            lines.append(("GEAR", "low" if game.gear == 1 else "high"))
        if game.rules.wet:
            lines.append(("ROAD", "wet"))
        for i, (name, value) in enumerate(lines):
            self.text(surface, name, (1030, 180 + 84 * i), 18)
            self.text(surface, value, (1030, 212 + 84 * i), 32)

    # ---- the original game -----------------------------------------------
    def original(self, surface, game) -> None:
        """Three lanes of seven lights, and two digits."""
        def place(lane, row):
            return 600 + (lane - 1) * 110, 640 - row * 68

        self.window(surface, (600, 24), "SECONDS", f"{game.seconds:2d}", 28)
        for x in (435, 545, 655, 765):
            edge = x in (435, 765)
            pygame.draw.line(surface, WHITE if edge else (110, 110, 110),
                             (x, 190), (x, 680), 4 if edge else 2)
        pygame.draw.line(surface, WHITE, (435, 190), (765, 190), 8)
        for lane in range(classic.LANES):
            for row in range(classic.ROWS):
                self.light(surface, place(lane, row), "off")
        for one in game.others:
            self.light(surface, place(one["lane"], one["row"]), "square",
                       ORANGE, 16)
        self.light(surface, place(game.lane, game.row),
                   "open diamond" if game.pusher else "up", RED, 24)
        self.bar(surface, (190, 260, 60, 340), game.gear, classic.GEARS, (),
                 "GEAR")
        for y, name, value in ((300, "LAPS DONE", f"{game.lap} of "
                                f"{game.rules.laps}"),
                               (420, "CRASHES", str(game.hits))):
            self.text(surface, name, (980, y), 20)
            self.text(surface, value, (980, y + 36), 34)


def draw_icon(big: pygame.Surface) -> None:
    pygame.draw.rect(big, (26, 58, 92), (0, 0, 1024, 1024),
                     border_radius=180)
    pygame.draw.rect(big, BLACK, (100, 100, 824, 824), border_radius=80)
    for x in (375, 649):
        for y in (170, 370, 570, 770):
            pygame.draw.rect(big, WHITE, (x - 10, y, 20, 90))
    for x, y in ((238, 260), (512, 400), (786, 200)):
        pygame.draw.rect(big, RED, (x - 65, y - 65, 130, 130),
                         border_radius=20)
    pygame.draw.polygon(big, CYAN, ((512, 620), (410, 820), (614, 820)))
