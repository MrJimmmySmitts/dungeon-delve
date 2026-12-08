"""The delver's progress on their own: experience from floors, and levels (no toolkit).

Each delve earns a point of experience for each floor gone down
(:func:`xp_earned`); the classic earns none. Level ``n`` takes :func:`xp_for`
it, each level a little further than the last, up to :data:`TOP`, the level of
the fourth ball (:data:`~dungeondelve.delve.aid.FOURTH_BALL_AT`), past which
more would change little.
"""

from __future__ import annotations

from dataclasses import dataclass

from dungeondelve.classic import Pinball
from dungeondelve.delve.aid import FOURTH_BALL_AT
from dungeondelve.delve.game import Delve

STEP = 2  # level 2 takes 2, level 3 4 more, level 4 6 more, ...
TOP = FOURTH_BALL_AT
"""The highest level."""


def xp_earned(game: Pinball | Delve) -> int:
    """Return the experience ``game`` earns: its floors gone down (none in the classic)."""
    return game.descended if isinstance(game, Delve) else 0


def xp_for(level: int) -> int:
    """Return the experience it takes to reach ``level`` (none for level 1 or below)."""
    steps = max(min(level, TOP) - 1, 0)
    return STEP * steps * (steps + 1) // 2


def level_for(xp: int) -> int:
    """Return the level ``xp`` experience reaches."""
    level = 1
    while level < TOP and xp >= xp_for(level + 1):
        level += 1
    return level


@dataclass(frozen=True)
class Progress:
    """Where the delver is: their experience, level, and how far into the next."""

    xp: int

    @property
    def level(self) -> int:
        """Return the level the experience reaches."""
        return level_for(self.xp)

    @property
    def top(self) -> bool:
        """Return whether the delver is at the highest level."""
        return self.level >= TOP

    @property
    def into(self) -> tuple[int, int]:
        """Return (experience into this level, what the next takes); (0, 0) at the top."""
        if self.top:
            return 0, 0
        start = xp_for(self.level)
        return self.xp - start, xp_for(self.level + 1) - start
