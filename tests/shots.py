"""Sending the ball where it's wanted, for the tests and ``tools/scenes.py``."""

from __future__ import annotations

from arcadekit.core import STEP, STEPS_A_SECOND
from arcadekit.vector import Vec
from ballkit.pinball import PinballGame

from dungeondelve.delve.game import DOWN
from dungeondelve.table import SLING, TABLE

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
    """Send the ball straight at ``shot`` (one of :data:`SHOTS`)."""
    ball = game.ball.radius
    if shot in MONSTERS:
        bumper = TABLE.bumpers[MONSTERS.index(shot)]
        place(game, bumper.centre + Vec(0, bumper.radius + ball + 0.3), Vec(0, -20))
    elif shot in RUNES:
        rune = TABLE.banks[0].targets[RUNES.index(shot)]
        place(game, Vec(2.0, rune.top + 0.7), Vec(-20, 0))
    elif shot == "wall":
        along = SLING.inner - SLING.top
        off = Vec(along.y, -along.x) * (1 / along.length)
        place(game, SLING.top + along * 0.5 + off * 1.2, off * -20)
    else:
        place(game, DOWN.centre + Vec(0, DOWN.radius + ball + 0.4), Vec(0, -12))


def shoot(game: PinballGame, *shots: str, apart: float = 0.2) -> None:
    """Make ``shots``, one every ``apart`` seconds."""
    for shot in shots:
        aim(game, shot)
        run(game, apart)
