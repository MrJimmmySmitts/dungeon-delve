# Dungeon Delve

How deep can you get? Take a party down a dungeon, floor by floor, on a pinball table.

## What it is

Dungeon Delve grew out of Number Go Up's Pinball (phase 5e of its Town Square plan):
the same table, now a dungeon the party goes down floor by floor. Decided 2026-12-08.

How it began, inside Number Go Up, is in [origins.md](origins.md).

Do a floor's quest and the stairs at the top of the table open; drop a ball down them and the
party goes a floor deeper, where everything scores more. The floor carries over from ball to ball.
There are two modes: **Delve**, the dungeon, and **Classic**, the plain table it grew from.

It's free and offline: no accounts, servers or tracking. It runs on Windows, Linux and Android,
and inside Number Go Up as one of its Side Quests.

## The world

A party goes down a dungeon, floor by floor, past monsters, runes and spiked walls. You're the
delver who leads it. There's no story beyond that. The words are plain and short: a finished game
says how deep the party got.

## How it plays

Launch the ball, strike monsters and light runes till the floor's quest is done, then send the
ball down the stairs: a floor deeper, every hit is worth more. The game is over when the last ball
drains. A game replays exactly from its seed.

### The table

The table is the old one, unchanged in its physics (described in `table.py`, and played by
the engine): a plunger lane down the right with a one-way gate, two flippers, three pop bumpers, two slingshots and a bank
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

**The crypt** is a second table (`delve/places.py`): every third floor (3, 6, 9 and on) is there,
and the rest are in the hall, the table above. Four monsters stand round the stairs, the runes are
on the right, and a third spiked wall is on the left. The lane, the flippers and all below them are
the hall's, and everything's worth the same. Its lair is all four monsters. A place is a table and
where its stairs are; another is one more description and a rule for which floors it's on.

### Scoring

- Every hit scores **times the floor** (this replaces the classic's rune multiplier):
  a monster 100, a spiked wall 10, a rune 500 (50 lit again), all three runes 2,000, the
  closed door 25.
- Going down scores **1,000 times the floor left**.
- The floor carries over from ball to ball. Three balls; a tilt as before.

### Levels: help, not power

A higher level never makes the table score more (`delve/aid.py`):

- **Ball saver**: none at level 1, 2 seconds more each level, up to 10. A ball that
  drains that soon after its launch is given back, once a ball, and never after a tilt.
- **Easier quests**: every second level asks a little less (2 fewer strikes, and every
  other step a rune bank or a lair strike fewer).
- **A fourth ball** at level 8, the highest.

On its own the game earns 1 XP for each floor gone down (level 2 takes 2, each level 2
more than the last); in Number Go Up, the character's level is used instead.

### Records

Each mode keeps its top 10 scores, each with the day it was played. A win always pops
them up (arcadeshell's records), the new game marked and the other mode's a pick away;
any other game does if it places, so the first ten games of a mode always do, then only
the ones that make the top 10.

<!-- engine: controls -->
### Controls

- ← and → (or Z and /) flip
- Hold ↓ or Enter to pull the plunger, let go to launch
- ↑ nudges (not too often)

| Control | Keys |
| --- | --- |
| Left | Left, A, Z |
| Right | Right, D, Slash |
| Action | Down, S, Enter |
| Up | Up, W |
| Pause | Space |

Variants: Delve, Classic.
<!-- engine: end -->

## What's in it

### Floors and quests

Each floor draws one quest, the same for the same seed and floor (`delve/quests.py`). Each is
one of AlloEngine's goals, described, told of every strike, rune bank and combo, and counting its own:

| Quest | Asks | Deeper |
| --- | --- | --- |
| Slay | 8 monster strikes | 2 more a floor, up to 20 |
| Runes | Light all three runes | twice from floor 4, three times from floor 7 |
| Clear the lair | Every monster struck at least twice | once more every third floor |
| Show your skill | A given named combo (not Descent) | from floor 3 |

### Named combos

Each shot within 3 seconds of the last keeps the chain going; a spiked wall keeps it
going too but is skipped over by the combos, so it never breaks one. When the shots end
in a combo, its name shows on the table a moment and the chain starts afresh
(`delve/combos.py`). Each combo is one of the engine's too, described, and asked at every shot
whether it's been made; the first in the table to say yes is the one. Each bonus is times the floor.

| Combo | Shots | Bonus |
| --- | --- | --- |
| Warding | The three runes, one after another | 5,000 |
| Ambush | Three different monsters | 3,000 |
| Smite | The same monster three times | 1,500 |
| Descent | A rune, then down the open stairs | 2,000, on top of going down |
| Charge | A spiked wall, then a monster within 1 second | 1,000 |

### Classic

The old table, its rules unchanged (`classic.py`): bumpers 100, slingshots 10, targets
500 and 5,000 for the bank, which raises the multiplier up to 5× until the ball drains.
It has its own best score, and in Number Go Up it keeps Pinball's old best.

## What it's made of

<!-- engine: roles -->
### Entity: what's there

None of its own.

### Behaviour: where they go next

None of its own.

### Action: what's done

None of its own.

### Effect: what's on someone for a while

None of its own.

### Rule: what's in force, told of each moment

Each a `Different`: Warding, Ambush.

Each a `Same`: Smite.

Each a `InOrder`: Descent, Charge.

The engine's own: `Combo`, `Count`, `Different`, `Each`, `Goal`, `InOrder`, `Same`.

### Piece: what's on the screen

The engine's own: `Dots`, `Words`.
<!-- engine: end -->

## How it looks and sounds

A light theme and a dark one, torchlight orange on each (`palette`). The drawing uses only the
theme's colours, so an app's own palette draws it as well.

It's in plain shapes, with no art: a monster is a ball with two eyes, lit when struck; a rune a box
that glows when lit; a spiked wall has teeth; the stairs are a barred door, then a dark hole with
steps. A combo's name shows on the table a moment. There's no sound.

## What was decided

- **The old table's physics stay as they were.** The dungeon is what its pieces mean and what
  hitting them does, so Classic can stay beside it on the same table.
- **The floor carries over** from ball to ball: a drain costs the ball, not the depth.
- **The level helps, and never scores more**: a saved ball, easier quests, a fourth ball.
- **The floor multiplies the score**, in place of Classic's multiplier.
- **Descent is never a quest**: it needs the stairs open, which is what a quest is for.
- **Made from the engine alone** (26 December 2026). AlloEngine holds every mechanic: the ball, the
  plunger, flippers, bumpers, slingshots, targets, nudging and tilting, holes, the ball saver, goals
  and combos, the look of a table, the save and the levels. What's here is the table, the numbers,
  the words, the dungeon's own pieces, and what a floor is. It plays and looks as it did, but for one
  thing: the flippers, the plunger and the spare balls stay in sight while the ball is down the stairs.
- **One of the engine's roles** (December 2026, before that). Quests and combos are rules, as each
  is in force
  and told of what happens. Nothing else is an element: the ball is the only thing that moves, by
  the table's physics, so there are no behaviours or entities; the ball saver and the wait down the
  stairs are single countdowns, so there are no effects; what the player does is work the table, so
  there are no actions; and the screen is one drawing, so there are no pieces.

## Where it stands

Both modes are built, on the computer and the phone. Version 0.4.0 plays as 0.3.5 did: it moved the
game onto AlloEngine, and its window and phone screen are arcadeshell's.

In play, a simple bot goes down 2 to 5 floors a game. Charge fires often, since the spiked walls
feed the monsters.

<!-- engine: kits -->
Made with: AlloEngine, arcadekit, sketchkit, hudkit, arcadeshell, ballkit.
<!-- engine: end -->

## What's next

- Tuning by playing, starting with Charge: its window or its bonus may want changing.
- Art, in place of the plain shapes, and sound.
- Prizes: in Number Go Up neither mode earns a prize box yet.
