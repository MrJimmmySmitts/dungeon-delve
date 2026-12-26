"""Sending the ball where it's wanted, for the tests and ``tools/scenes.py``."""

from __future__ import annotations

from arcadekit.core import STEP, STEPS_A_SECOND
from arcadekit.vector import Vec
from ballkit.pinball import PinballGame

from dungeondelve.delve.game import Delve
from dungeondelve.delve.places import HALL
from dungeondelve.table import SLING

MONSTERS = ("monster0", "monster1", "monster2")
RUNES = ("rune0", "rune1", "rune2")
SHOTS = (*MONSTERS, *RUNES, "wall", "stairs")
STILL = Vec()


def run(game: PinballGame, seconds: float) -> None:
    """Play on for ``seconds``."""
    for _ in range(round(seconds * STEPS_A_SECOND)):
        game.step()


def place(game: PinballGame, at: Vec, velocity: Vec = STILL) -> None:
    """Put the ball in play at ``at``, moving at ``velocity`` (units a second)."""
    game.start()
    game.serving = False
    game.ball.position = at
    game.ball.velocity = velocity * STEP


def aim(game: PinballGame, shot: str) -> None:
    """Send the ball straight at ``shot`` (one of :data:`SHOTS`, or a fourth monster)."""
    ball, table = game.ball.radius, game.table
    kind, which = shot.rstrip("0123456789"), int("0" + shot.lstrip("abcdefghijklmnopqrstuvwxyz"))
    if kind == "monster":
        bumper = table.bumpers[which]
        place(game, bumper.centre + Vec(0, bumper.radius + ball + 0.3), Vec(0, -20))
    elif kind == "rune":
        rune = table.banks[0].targets[which]
        side = 1 if rune.left < table.width / 2 else -1  # which side of it the table is
        beside = rune.right if side > 0 else rune.left
        place(game, Vec(beside + side * 1.4, rune.top + 0.7), Vec(-20 * side, 0))
    elif kind == "wall":
        along = SLING.inner - SLING.top
        off = Vec(along.y, -along.x) * (1 / along.length)
        place(game, SLING.top + along * 0.5 + off * 1.2, off * -20)
    else:
        stairs = game.place.stairs if isinstance(game, Delve) else HALL.stairs
        place(game, stairs.centre + Vec(0, stairs.radius + ball + 0.4), Vec(0, -12))


def shoot(game: PinballGame, *shots: str, apart: float = 0.2) -> None:
    """Make ``shots``, one every ``apart`` seconds."""
    for shot in shots:
        aim(game, shot)
        run(game, apart)
