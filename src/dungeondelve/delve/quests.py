"""Each floor's quest: what opens the stairs down (no toolkit).

A floor draws one quest, the same for the same game seed and floor
(:func:`pick`):

* **Slay** the monsters: :data:`SLAY_FIRST` strikes on the bumpers, 2 more a
  floor, up to :data:`SLAY_MOST`.
* **Runes**: light all three runes; twice from floor 4, three times from floor 7.
* **Clear the lair**: strike every monster at least twice, once more every third
  floor.
* **Show your skill** (from floor 3): make a given named combo
  (:mod:`~dungeondelve.delve.combos`).

The delver's level eases them (:func:`~dungeondelve.delve.aid.ease`): each step
of ease asks 2 fewer strikes, and every second step a rune bank or a lair strike
fewer; never less than :data:`LEAST_STRIKES` strikes, or one bank or strike.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum
from random import Random

from dungeondelve.delve.combos import AMBUSH, CHARGE, SMITE, WARDING
from dungeondelve.table import BUMPERS

SLAY_FIRST = 8
SLAY_MORE = 2  # a floor
SLAY_MOST = 20
LEAST_STRIKES = 4
LAIR_FIRST = 2
SKILL_FROM = 3  # the first floor that may ask for a combo
SKILLS = (AMBUSH, SMITE, WARDING, CHARGE)
"""The combos a quest may ask for (Descent needs the stairs open, so never)."""


class Kind(StrEnum):
    """What a quest asks for."""

    SLAY = "slay"
    RUNES = "runes"
    LAIR = "lair"
    SKILL = "skill"


@dataclass
class Quest:
    """A floor's quest and how far it's got; :attr:`done` opens the stairs."""

    kind: Kind
    need: int  # strikes (Slay), banks (Runes), strikes on each (Lair) or 1 (Skill)
    combo: str = ""  # the combo a Skill quest asks for
    strikes: list[int] = field(default_factory=lambda: [0] * len(BUMPERS))
    banks: int = 0
    shown: bool = False  # the combo was made

    @property
    def got(self) -> int:
        """Return how much of :attr:`need` is done so far."""
        if self.kind is Kind.SLAY:
            got = sum(self.strikes)
        elif self.kind is Kind.RUNES:
            got = self.banks
        elif self.kind is Kind.LAIR:
            got = min(self.strikes)
        else:
            got = int(self.shown)
        return min(got, self.need)

    @property
    def done(self) -> bool:
        """Return whether the quest is done (the stairs are open)."""
        return self.got >= self.need

    def struck(self, monster: int) -> None:
        """Count a strike on ``monster``."""
        self.strikes[monster] += 1

    def banked(self) -> None:
        """Count all three runes lit."""
        self.banks += 1

    def made(self, combo: str) -> None:
        """Count ``combo`` made, if it's the one asked for."""
        if combo == self.combo:
            self.shown = True

    @property
    def text(self) -> str:
        """Return what the quest asks, such as ``Slay 8 monsters``."""
        if self.kind is Kind.SLAY:
            return f"Slay {self.need} monsters"
        if self.kind is Kind.RUNES:
            return "Light the runes" + ("" if self.need == 1 else f" {self.need} times")
        if self.kind is Kind.LAIR:
            return "Clear the lair" + ("" if self.need == 1 else f": {self.need} on each")
        return f"Show your skill: {self.combo}"


def pick(seed: int, floor: int, ease: int = 0) -> Quest:
    """Return floor ``floor``'s quest in the game seeded ``seed``, eased by ``ease``."""
    random = Random(f"{seed}:{floor}")  # noqa: S311 - a game's quests, not a secret  # nosec B311
    kinds = [Kind.SLAY, Kind.RUNES, Kind.LAIR]
    if floor >= SKILL_FROM:
        kinds.append(Kind.SKILL)
    kind = random.choice(kinds)
    if kind is Kind.SLAY:
        asked = min(SLAY_MOST, SLAY_FIRST + SLAY_MORE * (floor - 1))
        return Quest(kind, max(LEAST_STRIKES, asked - SLAY_MORE * ease))
    if kind is Kind.RUNES:
        asked = 1 + (floor >= 4) + (floor >= 7)
        return Quest(kind, max(1, asked - ease // 2))
    if kind is Kind.LAIR:
        return Quest(kind, max(1, LAIR_FIRST + (floor - 1) // 3 - ease // 2))
    return Quest(kind, 1, combo=random.choice(SKILLS))
