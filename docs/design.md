# Dungeon Delve: the design

Dungeon Delve grew out of Number Go Up's Pinball (phase 5e of its Town Square plan):
the same table, now a dungeon the party goes down floor by floor. Decided 2026-12-08.

How it began, inside Number Go Up, is in [origins.md](origins.md).

## The table

The table is the old one, unchanged in its physics (`table.py`): a plunger lane down
the right with a one-way gate, two flippers, three pop bumpers, two slingshots and a bank
of three targets on the left; nudging, and a tilt after too many nudges at once. In
Delve its pieces are the dungeon's:

| Piece | In the dungeon |
| --- | --- |
| Bumpers | Monsters (a ball with two eyes; lit when struck) |
| Targets | Runes (glow when lit) |
| Slingshots | Spiked walls (teeth on the kicking face) |
| A new piece, top middle above the bumpers | The stairs down |

**The stairs** are a barred door, a post the ball bounces off for a few points, while
the floor's quest isn't done. Once it's done they open into a hole: a ball rolling over
it is caught, held a second while the party goes down, and kicked back out below.

## Floors and quests

Each floor draws one quest, the same for the same seed and floor (`delve/quests.py`). Each kind
is one of AlloEngine's Rules, told of every strike, rune bank and combo, and counting its own:

| Quest | Asks | Deeper |
| --- | --- | --- |
| Slay | 8 monster strikes | 2 more a floor, up to 20 |
| Runes | Light all three runes | twice from floor 4, three times from floor 7 |
| Clear the lair | Every monster struck at least twice | once more every third floor |
| Show your skill | A given named combo (not Descent) | from floor 3 |

## Scoring

- Every hit scores **times the floor** (this replaces the classic's rune multiplier):
  a monster 100, a spiked wall 10, a rune 500 (50 lit again), all three runes 2,000, the
  closed door 25.
- Going down scores **1,000 times the floor left**.
- The floor carries over from ball to ball. Three balls; a tilt as before.

## Named combos

Each shot within 3 seconds of the last keeps the chain going; a spiked wall keeps it
going too but is skipped over by the combos, so it never breaks one. When the shots end
in a combo, its name shows on the table a moment and the chain starts afresh
(`delve/combos.py`). Each combo is a Rule too, asked at every shot whether it's been made; the
first in the table to say yes is the one. Each bonus is times the floor.

| Combo | Shots | Bonus |
| --- | --- | --- |
| Warding | The three runes, one after another | 5,000 |
| Ambush | Three different monsters | 3,000 |
| Smite | The same monster three times | 1,500 |
| Descent | A rune, then down the open stairs | 2,000, on top of going down |
| Charge | A spiked wall, then a monster within 1 second | 1,000 |

## Levels: help, not power

A higher level never makes the table score more (`delve/aid.py`):

- **Ball saver**: none at level 1, 2 seconds more each level, up to 10. A ball that
  drains that soon after its launch is given back, once a ball, and never after a tilt.
- **Easier quests**: every second level asks a little less (2 fewer strikes, and every
  other step a rune bank or a lair strike fewer).
- **A fourth ball** at level 8, the highest.

On its own the game earns 1 XP for each floor gone down (level 2 takes 2, each level 2
more than the last); in Number Go Up, the character's level is used instead.

## Classic

The old table, its rules unchanged (`classic.py`): bumpers 100, slingshots 10, targets
500 and 5,000 for the bank, which raises the multiplier up to 5× until the ball drains.
It has its own best score, and in Number Go Up it keeps Pinball's old best.

## Not yet

- No prizes: in Number Go Up neither mode earns a prize box yet.
- Plain shapes, no art.
- Tuning by playing: a simple bot goes down 2 to 5 floors a game. Charge fires often,
  since the spiked walls feed the monsters; its window or bonus may want changing.

## Records

Each mode keeps its top 10 scores, each with the day it was played. A win always pops
them up (arcadeshell's records), the new game marked and the other mode's a pick away;
any other game does if it places, so the first ten games of a mode always do, then only
the ones that make the top 10.
