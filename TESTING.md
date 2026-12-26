# Testing

## Automatic tests

    uv run pytest

- `tests/test_classic.py`: the original game, its rules, its keys and a player
  who uses only the sounds
- `tests/test_game.py`: the rules of the new kinds of game
- `tests/test_app.py`: this game's keys, sounds and words, and a player who
  uses only the sounds
- `tests/test_shell.py`: menus, settings, speech, stopping, high scores and
  missing sound devices

They use dummy sound and video devices, and also run on GitHub for every push.
The build script starts the compiled game with `--self-test`, which checks its
files, its sound device and its speech libraries.

## What the tests of this game cover

- Lanes, edges, held keys and quick taps
- Speeding up, braking, wet roads and gears
- Relative speeds, passing and crashes
- That nothing can hit a car that stands, or from behind
- That a careful driver always finds a way through, at every difficulty
- That cars never drive through each other
- Checkpoints, the finish, the clock and the endless run
- Curves and all four kinds of practice
- That the four lanes differ in mono
- A driver who finishes races by listening only

## Tests that need a person

None of these had been done when version 1.1.0 was made.

- [ ] JAWS: every menu, a whole game, every question key
- [ ] NVDA: the same
- [ ] Windows speech with no screen reader running: the same
- [ ] Learn the sounds from scratch with ACCESSIBILITY.md, never having played
- [ ] A whole game in stereo with headphones
- [ ] A whole game in mono with one ear
- [ ] A whole game by keyboard with the screen off
- [ ] A blind and a sighted player taking turns or comparing scores
- [ ] Whether any sound is unpleasant, too loud or hides another
- [ ] Wireless headphones
- [ ] Install, play and uninstall on a clean computer
- [ ] High contrast and full screen, by a player with low vision

## Known limits

- The delay from a key press to the sound was not measured. The mixer's buffer
  is about 6 thousandths of a second, and the sound card adds more.
- The installer is not signed.
- Linux and macOS have not been tried.
