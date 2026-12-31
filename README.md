# LED Auto Race

Mattel's Auto Race of 1976, made again for blind and sighted players. You can
play it entirely by ear. Sighted players get a track made of lights. Both play
the same game by the same rules.

Drive four laps in 99 seconds or less, past the cars that come toward you. The
higher the gear, the faster they come.

Play starts the original. To play the newer games, set Game type in the main
menu to extended.

## Start

On Windows, download the installer from the [latest
release](https://github.com/krperry/led-auto-race/releases/latest) and run it.
You do not need Python or an administrator password. The installer is not
signed, so Windows may warn about it.

To run from the source code instead, install [uv](https://docs.astral.sh/uv/)
and use:

    uv run main.py

It speaks through JAWS, NVDA or another running screen reader, and uses
Windows speech if there is none.

New to the game? Open Help, then Learn the sounds.
[ACCESSIBILITY.md](ACCESSIBILITY.md) teaches the whole game by ear.

## How to play

The track has 3 lanes and 7 rows. You start at the bottom and drive up by
yourself. The other cars start at the top and come down, one or two at a time.

Press Space to start in gear 1. Up Arrow shifts to a higher gear, and Down
Arrow to a lower one. There are 4 gears. In a higher gear you drive faster,
and the other cars come faster too.

Left and Right Arrow change lanes. Each lane has its own note: low on the
left, high on the right. You hear your new lane.

Each car that comes has the note of its lane, once for each row. It gets
louder as it comes near. In your own lane it growls. Quick high beeps mean
that it is right before you. Change lanes!

If you crash, the other car pushes you back toward the start, with a beep for
each row. Change lanes quickly to get away from it.

A soft rising note tells how far you have come. Three bells mean that a lap is
done. Then you start at the bottom again.

To ask: S for the laps and the time, W for your lane, row and gear, D for the
other cars, and G for everything.

Under 30 seconds you are a world champion. Under 45 is professional, and 75 or
more means: leave the car in the garage!

| Key | What it does |
|---|---|
| Space bar | Start |
| Left and Right Arrow | Change lanes |
| Up Arrow | Faster |
| Down Arrow | Slower |
| S | The time and how far you are |
| W | Your lane, row and speed |
| D | The other cars |
| G | Everything about the game |
| Backspace, or Grave (`) | The last message again |
| F1 | What to do now. Press it again for the full help page. |
| Escape | Stop the game and open the game menu |

## Choose a game

The main menu has these lines, in this order:

1. **Play** starts the chosen game at once.
2. **Game type** is original or extended. Original is the game of the
   handheld. Extended has the newer games.
3. **Extended game** chooses one of the newer games. This line is there only
   when Game type is extended.
4. **Options** has the options of that type.
5. **High scores**, **Settings** and **Help** come last.

The game remembers what you chose, also the next time you start it.

## Options of the original

- **Speed:** regular, half speed, 50 percent faster or super fast
- **Oncoming cars:** 2 or 1
- **Laps:** 4, 2 or 8

Only games with the original's own choices, which are named first, count for
its high scores.

The sounds and speech for blind players are on at first. Turn them off in
Settings, under Sounds for blind players, and only the sounds of the handheld
are left.

[RESEARCH.md](RESEARCH.md) says how the original was studied and what is not
known.

## How to play the extended games

Set Game type to extended, and choose one under Extended game. Their practice
is in Options, under Practice.

1. Press the Space bar to start.
2. Hold Up Arrow to go faster. When you let go, you keep your speed.
3. When something is in your lane, change lanes with Left or Right Arrow, or
   brake with Down Arrow.
4. Reach the checkpoints for more time, and the finish for points.

## Keys of the extended games

| Key | What it does |
|---|---|
| Left and Right Arrow | Change lanes. Hold to go on. |
| Up Arrow | Go faster |
| Down Arrow | Brake |
| Space bar | Start |
| G | Change between low and high gear, if gears are on |
| T | Traffic: the nearest car or hazard in each lane |
| S | Score, time, and the distance to the next checkpoint |
| W | Your lane |
| V | Your speed |
| K | Numbers of this race |
| Backspace, or Grave (`) | The last message again |
| F1 | What to do now. Press it again for the full help page. |
| Escape | Stop the game and open the game menu |

The question keys never change the game.

## Rules of the extended games

- You see and hear 12 squares ahead. Lanes are numbered 1 to 4 from the left.
- Your top speed is 120 miles an hour. Other cars go 35 to 65. You never have
  to fear a car from behind.
- Hazards lie still, so you reach them sooner than cars. Dry or wet, they do
  not move.
- When you hit something, you stand still for 1.6 seconds and the clock goes
  on. Then you start from zero. Nothing can hit you while you stand.
- A car you pass is 10 points, and a checkpoint is 100. In a race with a
  finish, each second left is 10 more.
- Checkpoints are 3 miles apart. A mile goes by quickly in this game: at 60
  miles an hour it takes 20 seconds.
- A new car or hazard is put on the road only if there is still a way through
  at your speed. If you change speed or wait too long, braking helps.

| Difficulty | Other cars | Side by side | Time at the start | For each checkpoint |
|---|---|---|---|---|
| Easy | 35 to 45 | 1 | 80 seconds | 60 seconds |
| Standard | 35 to 55 | Up to 2 | 70 seconds | 50 seconds |
| Challenging | 35 to 65 | Up to 3 | 60 seconds | 40 seconds |

### Curves, wet roads and gears

- **Curves:** a sign comes 12 squares before. In a curve, a car above 75 miles
  an hour slides one lane to the outside every 1.3 seconds. In the outermost
  lane the rough edge slows it down instead. No new cars or hazards come in a
  curve.
- **Wet road:** you brake a little more than half as well, and change lanes
  more slowly.
- **Gears:** low gear is strong but ends at 65. High gear is weak below 45.
  You start in low gear, and again after a crash.

## The extended games

- **Checkpoint race:** five checkpoints, standard. The fifth is the finish.
- **Easy race:** the same with little traffic and much time.
- **Endless run:** there is no finish. Each checkpoint gives 2 seconds less
  than the one before, down to 22.
- **Advanced race:** a checkpoint race with curves on a wet road.
- **Custom race:** choose the difficulty, length, curves, wet road and gears.
- **Practice:** hazards, one car, traffic, and braking before a barrier. There
  is no clock.

## Options of the extended games

The Custom race uses these. The other races have settings of their own.

- **Difficulty:** easy; standard; challenging. At first standard.
- **Length:** 3 checkpoints; 5 checkpoints; 10 checkpoints; until the time is
  up. At first 5 checkpoints.
- **Curves:** off at first
- **Wet road:** off at first
- **Gears:** automatic; low and high, with G. At first automatic.
- **Practice:** Hazards on the road; One car; Traffic; Braking; Practice
  guide.

## Game controller

You can play with a game controller, but you never need one. Turn on Game
controllers in Settings, and it works as soon as you connect it. The names are
those of an Xbox controller. On a PlayStation controller, A is Cross, B is
Circle, X is Square and Y is Triangle.

### The original game

| Control | What it does |
| --- | --- |
| Directional pad or left stick, left and right | Change lanes. |
| Directional pad or left stick, up | Faster. |
| Directional pad or left stick, down | Slower. |
| A | Start. |
| X | Everything about the game. |
| Y | The other cars. |
| Left bumper | Your lane, row and speed. |
| Right bumper | The time and how far you are. |
| Left trigger | Slower. |
| Right trigger | Faster. |

### The extended games

| Control | What it does |
| --- | --- |
| Directional pad or left stick, left and right | Change lanes. Hold to go on. |
| Directional pad or left stick, up | Go faster. |
| Directional pad or left stick, down | Brake. |
| A | Start. |
| B | Your speed. |
| X | Change between low and high gear, if gears are on. |
| Y | Traffic: the nearest car or hazard in each lane. |
| Left bumper | Your lane. |
| Right bumper | Score, time, and the distance to the next checkpoint. |
| Left trigger | Brake. |
| Right trigger | Go faster. |
| Right stick, up and down | Choose one of these, and press the stick to do it: Numbers of this race. |

### In every game

| Control | What it does |
| --- | --- |
| Start | Stop the game and open the game menu, or go on. |
| Back | What to do now. Press it again for the full help page. |
| Press the left stick | The last message again. |

### In the menus

| Control | What it does |
| --- | --- |
| Directional pad or left stick | Up and down choose a line. Hold it to go on. Left goes back. |
| A | Choose the line. |
| B | Go back. |
| X | The last message again. |
| Left and right bumper | The first and the last line. |
| Back | Help. |

The controller vibrates with what happens in the game, if it can. Controller
vibration, in Settings, turns that on or off.

## Updates and problem reports

If you installed this game by itself, it can look for a new version. Choose
Check for updates in the main menu. If there is one, you hear its number, and
you decide whether to install it. Your scores and settings stay. The game
looks by itself only if you turn on Look for updates at the start, in
Settings. Then it asks GitHub, where the game is published, and tells it
nothing about you.

If the game stops with an error or does not answer any more, it writes a
report. The next time you open the game, it asks what to do with it. You can
also choose Send a problem report in the Help menu. You can read the report,
save a copy, write an email with it, or delete it. Nothing is ever sent until
you send the email yourself.

The report tells what went wrong in the game, and the versions of the game, of
Windows and of your screen reader. Your name, your files and other personal
information are not in it. Open the log folder shows where the reports are.
Only the last five are kept.

If you play this game in LED Games, the lines for updates and reports are in
the Settings of LED Games instead. Game controllers, Controller vibration,
Sounds for blind players and the Opening announcement follow the Settings of
LED Games there, until you change one of them in this game.

## Settings

The game remembers your choices and high scores in `%APPDATA%\LED Auto Race`.

- Sounds for blind players: on or off. When off, a game has only the game
  sounds and no speech.
- Game sounds: on or off. These are all the other sounds in a game. When off,
  the sounds for blind players and the opening announcement do not change.
- Announcements: full, short or off
- Speakers: stereo or mono. Mono takes the pan away. The notes still tell the
  four lanes.

- Volumes: a master volume and one for each kind of sound. Each can be turned
  off.
- Display: brightness, high contrast, full screen. The window can be any size.
- Opening announcement: on, off, or play it now
- Try the sound device again: if it did not open at the start
- Restore the default settings: asks first

Settings change what you hear and see. They never make the game easier. Your
screen reader sets the volume of the speech.

## Menus

Use Up and Down Arrow or Tab, then Enter or Right Arrow. Left Arrow or Escape
goes back. The mouse also works, but is never needed. Leaving the window stops
the game. When you go on, three ticks count you in.

## Opening announcement

An announcer welcomes you each time the game starts. Any key skips it, and it
can be turned off or played again in Settings. The words are in
`assets/announcement.txt`. This makes `assets/welcome.wav` from them:

    uv run make_announcement.py

That uses Windows speech. To use a better voice, record the words and the last
line as two 16-bit WAV files:

    uv run make_announcement.py --voice words.wav --call shout.wav

The other sounds in it are made by `sounds.py`. There is no music. If the file
is missing, the game's own speech welcomes you.

## Build the Windows installer

    pwsh -File build.ps1

This compiles the game with PyInstaller, runs a self-test on the result and
makes `dist/LEDAutoRaceSetup-<version>.exe` with Inno Setup 6. The installer
needs no administrator password, and players do not need Python. If Inno Setup
is not in `C:\tools\Inno Setup 6`, change the path in `build.ps1`.

The game is made for Windows. The rules, sounds and picture should also work
on Linux and macOS, but that has not been tried.

## Make a release

1. Set the new version in `main.py` and `pyproject.toml`.
2. Add a part for it to the top of `CHANGELOG.md`.
3. Commit and push to `main`.
4. Run `pwsh -File release.ps1`.

This runs the tests, builds the installer, and publishes it on GitHub with the
changelog's part as the notes. You need the [GitHub command
line](https://cli.github.com/).

## Files

- `classic.py`: the rules of the original, with no sound, picture or keys
- `handheld.py`: the keys, words and sounds of the original
- `original.py`: starts the original or an extended game
- `game.py`: the rules of the extended games

- `engine.py`: the steady clock under the rules
- `gamemenu.py`: the main menu, with the games and their options
- `gamepad.py` and `gamepad_keys.py`: game controllers, the same in all LED
  games
- `main.py`: this game's keys, words and use of sounds
- `shell.py`: menus, speech, settings and the window
- `sounds.py` and `waves.py`: every sound, made from arithmetic
- `picture.py` and `panel.py`: the drawing
- `make_announcement.py`, `make_icon.py` and `make_help.py`: make the files in
  `assets`
- `tests/`: run with `uv run pytest`

More to read: [ARCHITECTURE.md](ARCHITECTURE.md), [RESEARCH.md](RESEARCH.md),
[TESTING.md](TESTING.md), [CHECKLIST.md](CHECKLIST.md),
[CHANGELOG.md](CHANGELOG.md) and [ANNOUNCEMENT.md](ANNOUNCEMENT.md).

## License and credits

LED Auto Race is open source under the [MIT License](LICENSE). It is by Ken
Perry and builds on [LED Baseball](https://github.com/krperry/led-baseball)
and [LED Football](https://github.com/krperry/mattal-football).

The installer also contains Python, pygame-ce (LGPL), numpy,
accessible_output2 and other libraries under their own licenses. Their texts
are in the `licenses` folder where the game is installed.

This is a fan-made game. It is not connected with Mattel, and contains no part
of its programs, manuals, recordings or artwork.
