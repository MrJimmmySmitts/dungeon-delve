"""Dungeon Delve inside another app (Number Go Up): everything it takes, in one place (no toolkit).

The game itself, without the standalone save, its progress or its keeper
(:mod:`dungeondelve.keeper`, :mod:`dungeondelve.save`, :mod:`dungeondelve.ledger`,
:mod:`dungeondelve.progress`) and without the apps (:mod:`dungeondelve.desktop`,
:mod:`dungeondelve.phone`): the host app keeps its own player, save and menus.

- :data:`SPEC`: the game, for arcadeshell's screens.
- :class:`Delver` (who plays: their level).
- :func:`make` (a game of either mode), :data:`MODES`, :data:`DELVE` and
  :data:`CLASSIC` (the modes).
- :class:`Delve` (the dungeon), :class:`Pinball` (the classic) and :class:`Table`
  (the table they share).

``tests/test_embed.py`` checks that none of this brings in the standalone app.
"""

from __future__ import annotations

from dungeondelve.classic import Pinball
from dungeondelve.delve.game import Delve
from dungeondelve.delver import Delver
from dungeondelve.modes import CLASSIC, DELVE, MODES, make
from dungeondelve.spec import SPEC
from dungeondelve.table import Table

__all__ = [
    "CLASSIC",
    "DELVE",
    "MODES",
    "SPEC",
    "Delve",
    "Delver",
    "Pinball",
    "Table",
    "make",
]
