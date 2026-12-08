"""Either mode drawn, for the spec: the dungeon or the old table."""

from __future__ import annotations

from sketchkit.sketch import Sketch

from dungeondelve.classic import Pinball
from dungeondelve.delve.game import Delve
from dungeondelve.drawing import classic, delve


def draw_game(sketch: Sketch, game: Pinball | Delve) -> None:
    """Draw ``game``, whichever mode it is."""
    if isinstance(game, Delve):
        delve.draw(sketch, game)
    else:
        classic.draw(sketch, game)
