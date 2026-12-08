"""Who delves: a :class:`Delver` and their level (no toolkit).

The level only helps (:mod:`dungeondelve.delve.aid`). On its own, the game
raises it from the floors gone down (:mod:`dungeondelve.progress`); an app may
bring its own (such as a character's level) instead.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Delver:
    """The delver's level."""

    level: int = 1
