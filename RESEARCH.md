# Research

The game that Play starts is Mattel's Auto Race of 1976. This says what is
known about it, how it was found, and what is a guess.

## Sources

Read on 24 and 25 December 2026:

- **Manual:** [Internet
  Archive](https://archive.org/details/manuals-handheld-games-Mattel-AutoRace)
- **Video:** [YouTube,
  JiOtM5XMVsw](https://www.youtube.com/watch?v=JiOtM5XMVsw), used for the
  speeds and the beep of a crash
- **Video:** [YouTube,
  MGKaWcCcbTY](https://www.youtube.com/watch?v=MGKaWcCcbTY), Tim's Tiny
  Arcade, used for how a whole race goes
- [The Strong National Museum of Play on handheld
  games](https://www.museumofplay.org/blog/i-wanna-hold-your-handheld-game/)
- [Sean Riddle on the first Mattel LED
  games](https://www.seanriddle.com/firstmattelledgames.html)
- [Handheld Empire's list of Mattel
  games](https://handheldempire.com/manufacturer.jsp?manufacturer=40)

## History

- Both the museum and Sean Riddle date Mattel's Auto Race to 1976, and
  describe it as the first handheld game with solid-state electronics and an
  LED display.
- It had a track with three lanes. Its whole program fit in a chip with 512
  bytes.
- The sources name George Klose and Mark Lesser as its designers.
- Handheld Empire lists it as model 9879 and gives 1977. The two years are not
  explained there.

## How it plays

| Fact | Finding | Source |
|---|---|---|
| Lights | 3 lanes by 7 rows, and 2 digits | manual, videos |
| A race | 4 laps in at most 99 seconds | manual |
| Gears | 4; the race starts in the first | manual |
| Your car in gear 2 | a row in about 1.34 s | video |
| Other cars in gear 2 | a row in about 0.2 s; 0.1 to 0.6 s at the top; at most two at a time | video |
| A crash | the other car pushes you back | manual, video |
| Beep of a crash | about 968 Hz for 0.18 s | video |
| Victory | about 947 and 2110 Hz in turns for 1.3 s | video |

## Guesses

- The speeds of the other gears. Here they grow evenly with the gear. That
  fits the ratings in the manual, such as under 30 seconds for a world
  champion.
- How a car chooses its lane
- The sound of the engine and of a lost race

## Not in the original

- Other speeds, fewer cars, and 2 or 8 laps
- The sounds that tell a blind player what the lights show, and all speech.
  One setting turns them off.

## The new kinds of game

They are not from any handheld. These are their own ideas:

- Four lanes instead of three, and a view of 12 squares
- Speed that you control smoothly, with optional gears
- Checkpoints that add time, instead of laps against a clock
- Traffic with speeds of its own, which always leaves a way through
- Crashes that cost time and never end the race
- Curves, a wet road, an endless run and four kinds of practice
- A note for each lane
- The colours, shapes, layout and every sound

## Where everything here comes from

- **Rules, drawing and words:** written for this game.
- **Sounds:** made from arithmetic by `sounds.py` and `waves.py`. There are no
  recordings of any device, and no music.
- **Voice in the opening announcement:** the speech that comes with Windows.
- **Code for menus, speech and sound:** adapted from LED Baseball and LED
  Football, by the same author, under the MIT License.
- **Icon:** drawn by `picture.py`.

No program, picture or recording of the handheld is in this game. Its sounds
are made again from arithmetic. The manual and the videos were only used to
learn how it plays.
