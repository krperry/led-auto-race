"""The sounds of LED Auto Race, all made from arithmetic.

Each lane has one note, from low on the left to high on the right, for your
car and for everything on the road. So one ear is enough.
"""
import numpy as np

from waves import (RATE, bell, fall_off, join, mix, noise, pulse, silence,
                   slide, soft)

LANE_NOTES = (165, 262, 415, 659)


# ---- your car ------------------------------------------------------------
def engine(step: int, gear: int) -> np.ndarray:
    """A hum that repeats without a seam. A step is 5 miles an hour."""
    hum = 40 + 5 * step + (30 if gear == 1 else 0)
    t = np.arange(RATE // 5) / RATE              # a whole number of waves
    wave = sum(np.sin(2 * np.pi * hum * n * t) / n for n in (1, 2, 3, 4))
    return 0.3 * wave * (0.75 - 0.25 * np.cos(2 * np.pi * 10 * t))


def lane(number: int) -> np.ndarray:
    """You change lanes: the tires, and the note of your new lane."""
    return mix(soft(LANE_NOTES[number], 0.12, 0.6),
               noise(0.09, 0.2, 0.01, 8))


def edge() -> np.ndarray:
    """There is no lane on that side."""
    return join(soft(75, 0.05, 0.8), silence(0.02), soft(75, 0.05, 0.8))


def gear(number: int) -> np.ndarray:
    click = noise(0.02, 0.5, 0.002, 4)
    return join(click, soft(180 if number == 1 else 360, 0.07, 0.6))


# ---- on the road ---------------------------------------------------------
def car(number: int, yours: bool, coming: bool) -> np.ndarray:
    """A car in a lane: two honks if it comes nearer, one if it does not.

    In your own lane it growls.
    """
    note = LANE_NOTES[number]
    honk = pulse(note, 0.04, 0.45, 0.3)
    if yours:
        honk = mix(honk, pulse(note / 2.02, 0.04, 0.5, 0.5),
                   pulse(note * 1.06, 0.04, 0.35, 0.3))
    return join(honk, silence(0.02), honk) if coming else honk


def hazard(number: int, yours: bool) -> np.ndarray:
    """Something lies on the road: a rattle with the note of the lane."""
    note = LANE_NOTES[number]
    part = mix(fall_off(noise(0.025, 0.6, 0.001, 4)), bell(note, 0.03, 0.7))
    if yours:
        part = mix(part, pulse(note / 2.02, 0.03, 0.5, 0.5))
    return join(part, silence(0.01), part, silence(0.01), part)


def warning() -> np.ndarray:
    """You will hit something in your lane in less than a second."""
    part = pulse(1400, 0.035, 0.6, 0.2)
    return join(part, silence(0.025), part)


def passed(number: int) -> np.ndarray:
    note = LANE_NOTES[number]
    return mix(slide(note * 1.2, note * 0.7, 0.16, 0.35, 0.05),
               noise(0.16, 0.2, 0.05, 10))


def crash() -> np.ndarray:
    return mix(fall_off(noise(0.6, 0.8, 0.002, 12)),
               slide(300, 50, 0.45, 0.6), bell(740, 0.2, 0.3))


def back() -> np.ndarray:
    """The motor starts again."""
    return join(*(slide(60, 110, 0.07, 0.6) for _ in range(3)),
                slide(80, 200, 0.2, 0.6))


def barrier() -> np.ndarray:
    return join(*(pulse(tone, 0.08, 0.5, 0.4)
                  for tone in (440, 330, 440, 330)))


def stopped() -> np.ndarray:
    return join(bell(784, 0.1, 0.7), bell(1047, 0.25, 0.7))


# ---- curves --------------------------------------------------------------
def curve_ahead(way: int) -> np.ndarray:
    """A sign: three slides, up for right and down for left."""
    ends = (400, 700) if way > 0 else (400, 230)
    return join(*(part for _ in range(3)
                  for part in (slide(*ends, 0.09, 0.6), silence(0.03))))


def curve(way: int) -> np.ndarray:
    return slide(*((400, 800) if way > 0 else (400, 200)), 0.45, 0.6, 0.05)


def curve_over() -> np.ndarray:
    return join(soft(400, 0.09, 0.6), silence(0.04), soft(400, 0.09, 0.6))


def skid(number: int) -> np.ndarray:
    """You slide outward into this lane."""
    return join(mix(slide(1500, 1100, 0.15, 0.4), noise(0.15, 0.3, 0.02, 3)),
                soft(LANE_NOTES[number], 0.12, 0.6))


def rough() -> np.ndarray:
    return join(*(mix(soft(65, 0.035, 0.8), noise(0.035, 0.4, 0.005, 15))
                  for _ in range(6)))


# ---- the race ------------------------------------------------------------
def start() -> np.ndarray:
    return join(pulse(330, 0.1, 0.5, 0.3), silence(0.05),
                pulse(330, 0.1, 0.5, 0.3), silence(0.05),
                pulse(660, 0.25, 0.5, 0.3))


def checkpoint() -> np.ndarray:
    return join(*(bell(tone, 0.1, 0.8) for tone in (659, 880, 1175)),
                bell(1319, 0.3, 0.8))


def finish() -> np.ndarray:
    return join(*(part for tone in (523, 659, 784, 1047, 784)
                  for part in (pulse(tone, 0.09, 0.5, 0.3), silence(0.02))),
                pulse(1047, 0.4, 0.5, 0.3, 0.08))


def time_left() -> np.ndarray:
    return bell(2093, 0.07, 0.6)


def over() -> np.ndarray:
    return join(pulse(392, 0.15, 0.5, 0.3), silence(0.04),
                pulse(330, 0.15, 0.5, 0.3), silence(0.04),
                pulse(262, 0.5, 0.5, 0.3, 0.1))


# ---- the original game ---------------------------------------------------
THREE_LANES = (196, 330, 587)            # left, middle and right
UP_THE_TRACK = 1                         # your notes go up with you


def your_lane(number: int) -> np.ndarray:
    return soft(THREE_LANES[number], 0.11, 0.6)


def your_row(row: int) -> np.ndarray:
    """How far you have come."""
    way = UP_THE_TRACK * row
    return soft(660 * 2 ** (way / 6), 0.05, 0.3)


def comes(number: int, away: int, yours: bool) -> np.ndarray:
    """Something comes toward you in this lane, this many rows ahead."""
    note = THREE_LANES[number]
    part = pulse(note, 0.055, 0.5, 0.3)
    if yours:
        part = mix(part, pulse(note / 2.02, 0.055, 0.5, 0.5),
                   pulse(note * 1.06, 0.055, 0.4, 0.3))
    return part * (1.0 - 0.12 * min(6, away))


def watch_out() -> np.ndarray:
    part = pulse(1400, 0.03, 0.6, 0.2)
    return join(part, silence(0.025), part)


def gear_step(gear: int) -> np.ndarray:
    return join(noise(0.015, 0.5, 0.002, 4), soft(150 * gear, 0.07, 0.6))


def no_way() -> np.ndarray:
    return join(soft(75, 0.05, 0.8), silence(0.02), soft(75, 0.05, 0.8))


def lap_done() -> np.ndarray:
    return join(*(bell(tone, 0.08, 0.8) for tone in (784, 988, 1319)))


# The rest sound like the handheld. RESEARCH.md says which were measured.
def beep_once() -> np.ndarray:
    return pulse(968, 0.18, 0.45, 0.5)


def running(gear: int) -> np.ndarray:
    """The motor: a soft buzz that repeats without a seam."""
    return pulse(20 * (gear + 1), 0.2, 0.10, 0.5, 0)


def victory_siren() -> np.ndarray:
    """The laps are done in time: beeping."""
    turn = (pulse(947, 0.11, 0.45, 0.5), pulse(2110, 0.11, 0.35, 0.5))
    return join(*(turn * 6))


def defeat() -> np.ndarray:
    return pulse(180, 1.2, 0.45, 0.5)


# ---- the opening announcement --------------------------------------------
def motor(steps, gear_number: int = 2) -> np.ndarray:
    return join(*(engine(step, gear_number) for step in steps))


def intro_start() -> np.ndarray:
    """Cars go by, and one starts its motor."""
    wave = join(back(), motor(range(0, 20)))
    for at, number in ((1.2, 3), (2.4, 0), (3.4, 2)):
        begin, part = int(RATE * at), passed(number)
        wave[begin:begin + len(part)] += part
    return wave * 0.7


def intro_end() -> np.ndarray:
    """The race is on."""
    return join(silence(0.15), start(), motor(range(4, 24)) * 0.8,
                passed(1), silence(0.2))
