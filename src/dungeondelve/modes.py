"""The two modes, Delve and Classic, and making a game of either (no toolkit).

Delve is the game: first, and what's picked until another is. Classic, the old
table, stays beside it as a separate mode, with its own best score.
"""

from __future__ import annotations

from dungeondelve.classic import Pinball
from dungeondelve.delve.game import Delve
from dungeondelve.delver import Delver

DELVE = "delve"
CLASSIC = "classic"
MODES = ((DELVE, "Delve"), (CLASSIC, "Classic"))
"""(key, name) for each mode, Delve first."""


def make(seed: int, mode: str, delver: Delver | None = None) -> Pinball | Delve:
    """Return a new game of ``mode`` (Delve for anything but :data:`CLASSIC`).

    ``delver`` brings the level, which helps in Delve (the classic has none).
    """
    if mode == CLASSIC:
        return Pinball(seed)
    return Delve(seed, (delver or Delver()).level)
