"""Noting a finished game in the save: its score, how deep it got, the experience it earns.

:func:`note` changes the :class:`~dungeondelve.save.Save` and returns what happened
(:class:`Finished`), for the words that announce it (:mod:`dungeondelve.words`).
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from recordkit.entry import Entry, utc_now

from dungeondelve.classic import Pinball
from dungeondelve.delve.game import Delve
from dungeondelve.modes import CLASSIC, DELVE
from dungeondelve.progress import level_for, xp_earned
from dungeondelve.save import RANKING, Save, best


@dataclass(frozen=True)
class Finished:
    """A game just noted: its mode and score against the best, how deep, what was learnt."""

    mode: str
    score: int
    best_before: int  # 0 before the first game
    floor: int  # the floor it reached (0 in the classic)
    xp: int
    level_before: int
    level_after: int

    @property
    def new_best(self) -> bool:
        """Return whether it scored more than ever before."""
        return self.score > self.best_before

    @property
    def levelled(self) -> bool:
        """Return whether the delver went up a level."""
        return self.level_after > self.level_before


def note(save: Save, game: Pinball | Delve, at: datetime | None = None) -> Finished:
    """Note ``game`` in ``save``: its score, how deep it got and its experience."""
    mode, floor = (DELVE, game.floor) if isinstance(game, Delve) else (CLASSIC, 0)
    before = best(save, mode)
    level_before = level_for(save.xp)
    xp = xp_earned(game)
    save.xp += xp
    save.played[mode] = save.played.get(mode, 0) + 1
    entry = Entry(game.score, game.seconds, won=game.won, at=at or utc_now())
    save.records.note(mode, entry, RANKING)
    save.deepest = max(save.deepest, floor)
    save.floors += xp
    return Finished(mode, game.score, before, floor, xp, level_before, level_for(save.xp))
