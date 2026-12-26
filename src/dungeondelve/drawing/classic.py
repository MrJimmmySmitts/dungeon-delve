"""How Classic looks: the engine's table, and what everything's multiplied by (no toolkit)."""

from __future__ import annotations

from typing import Any

from ballkit.tablelook import TableLook, centred, usual
from hudkit.showing import Words

from dungeondelve.table import MIDDLE, NOTE_Y, TABLE


def times(game: Any) -> str:
    """Return the multiplier, past the first, while there's nothing more pressing to say."""
    pressing = game.tilted_over or game.nudged.warned
    return "" if game.times == 1 or pressing else f"{game.times}×"


LOOK = TableLook((
    *usual(TABLE, NOTE_Y),
    Words("times", centred(MIDDLE, NOTE_Y), times,
          lambda _game, colours: colours.amber, bold=True),
))  # fmt: skip
