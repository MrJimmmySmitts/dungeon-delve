"""The game drawn, on the engine's look for a table (no toolkit).

:mod:`~dungeondelve.drawing.delve` says how the dungeon differs from it, and
:mod:`~dungeondelve.drawing.classic` the old table; :func:`draw` draws either.
"""

from __future__ import annotations

from sketchkit.sketch import Sketch

from dungeondelve.classic import Pinball
from dungeondelve.delve.game import Delve
from dungeondelve.drawing import classic, delve


def draw(sketch: Sketch, game: Pinball | Delve) -> None:
    """Draw a game of either mode."""
    look = delve.LOOK if isinstance(game, Delve) else classic.LOOK
    look.draw(sketch, game)
