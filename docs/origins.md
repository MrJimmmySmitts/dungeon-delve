# Dungeon Delve: how it began

Before Dungeon Delve was a game of its own, it was designed and built inside
[Number Go Up](https://github.com/MrJimmmySmitts/number-go-up), in that app's `docs/tavern-games.md`. These
are its sections from there, moved here unchanged on 2026-12-10 as the game's history.
Names and paths in them are the app's at the time. What the game is now is
[design.md](design.md).

## Pinball (built)

Now **Dungeon Delve**, a game of its own in
[dungeon-delve](https://github.com/MrJimmmySmitts/dungeon-delve): this table as a dungeon
gone down floor by floor, with the classic beside it; the app imports it, with the
character's level as the delver's ([town-square.md](town-square.md), phase 5e). What
follows is how the table was built here.

One table of our own, 20 by 36 units, inspired by the space pinball of the Minesweeper era
but not a copy (no names, layout or art from it):

- **Layout:** rounded top corners; a plunger lane down the right with a one-way gate at its
  top; three pop bumpers in the upper middle; a bank of three targets on the left wall; two
  slingshots above the flippers, with an inlane between each and the side; slopes down to
  the flippers; and the drain between them (about two balls wide, as on a real table).
- **Plunger:** hold down or Enter to pull it back (fully in a second) and let go to launch.
  A weak launch rolls back to try again.
- **Flippers** (left: ←, A or Z; right: →, D or /) swing up in about 0.04 seconds and fall
  back more slowly. They're moving bars (`arcadekit.flipper`, in alloworld-kits): the ball bounces off
  them relative to their motion where it meets them, so the tip hits hardest, and they turn
  in the same small pieces the ball moves in, so a swing can't pass through the ball.
  Holding one up cradles the ball.
- **Scoring:** bumpers 100 and a kick; slingshots 10 and a kick (only on a real hit, not a
  ball rolling down them); targets 500, and lighting all three scores 5,000 and raises the
  multiplier (up to 5x) for the rest of that ball. Three balls; the record is the best score.
- **Nudging** (↑ or W) jolts the ball up and a little to one side. Two nudges close together
  warn ("Careful!"); a third tilts the table: dead flippers, no kicks and no points until
  that ball drains. Each nudge counts for two seconds.
- Gravity is 50 units a second each second, a little livelier than a real table; the ball
  never goes faster than 120. A long game costs about 2.5% of one core.
