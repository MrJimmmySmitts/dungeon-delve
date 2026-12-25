"""Each floor's quest: what opens the stairs down (no toolkit).

Each kind of quest is a :class:`Quest`, one of AlloEngine's rules: in force on its floor, told of
what happens there (a monster struck, the runes all lit, a combo made) and counting only what it
asks for. A new kind is a class of its own and a place in :data:`KINDS`.

A floor draws one quest, the same for the same game seed and floor (:func:`pick`). The delver's
level eases them (:func:`~dungeondelve.delve.aid.ease`).
"""

from __future__ import annotations

from abc import abstractmethod
from dataclasses import dataclass, field
from random import Random
from typing import ClassVar, Self

from arcadekit.rules import Rule

from dungeondelve.delve.combos import AMBUSH, CHARGE, SMITE, WARDING, Combo
from dungeondelve.table import BUMPERS

SLAY_FIRST = 8
SLAY_MORE = 2  # a floor
SLAY_MOST = 20
LEAST_STRIKES = 4
LAIR_FIRST = 2
SKILLS: tuple[Combo, ...] = (AMBUSH, SMITE, WARDING, CHARGE)
"""The combos a quest may ask for (Descent needs the stairs open, so never)."""


@dataclass
class Quest(Rule):
    """A floor's quest and how far it's got; :attr:`done` opens the stairs."""

    first_floor: ClassVar[int] = 1  # the first that may ask for it

    need: int

    @classmethod
    @abstractmethod
    def asked(cls, floor: int, ease: int, random: Random) -> Self:
        """Return what floor ``floor`` asks, eased by ``ease``."""

    @property
    @abstractmethod
    def text(self) -> str:
        """Return what it asks, such as ``Slay 8 monsters``."""

    @property
    @abstractmethod
    def count(self) -> int:
        """Return how much of what it asks for has been done, even past :attr:`need`."""

    @property
    def got(self) -> int:
        """Return how much of :attr:`need` is done so far."""
        return min(self.count, self.need)

    @property
    def done(self) -> bool:
        """Return whether the quest is done (the stairs are open)."""
        return self.count >= self.need

    # ----- the floor's moments: nothing, unless a quest says -----

    def struck(self, monster: int) -> None:
        """Hear of a strike on ``monster``."""

    def banked(self) -> None:
        """Hear of all three runes lit."""

    def made(self, combo: Combo) -> None:
        """Hear of ``combo`` made."""


@dataclass
class Slay(Quest):
    """Strike the monsters, any of them: more on each floor, up to a most."""

    strikes: int = 0

    @classmethod
    def asked(cls, floor: int, ease: int, random: Random) -> Self:
        """Return 8 strikes and 2 more a floor, up to 20; 2 fewer each step of ease, 4 at least."""
        del random
        strikes = min(SLAY_MOST, SLAY_FIRST + SLAY_MORE * (floor - 1))
        return cls(max(LEAST_STRIKES, strikes - SLAY_MORE * ease))

    @property
    def text(self) -> str:
        """Return how many to slay."""
        return f"Slay {self.need} monsters"

    @property
    def count(self) -> int:
        """Return the strikes so far."""
        return self.strikes

    def struck(self, monster: int) -> None:
        """Count it, whichever it was."""
        del monster
        self.strikes += 1


@dataclass
class Runes(Quest):
    """Light all three runes: twice from floor 4, three times from floor 7."""

    banks: int = 0

    @classmethod
    def asked(cls, floor: int, ease: int, random: Random) -> Self:
        """Return how many times to light them, one fewer every second step of ease."""
        del random
        return cls(max(1, 1 + (floor >= 4) + (floor >= 7) - ease // 2))

    @property
    def text(self) -> str:
        """Return how many times to light them."""
        return "Light the runes" + ("" if self.need == 1 else f" {self.need} times")

    @property
    def count(self) -> int:
        """Return the times they've all been lit."""
        return self.banks

    def banked(self) -> None:
        """Count it."""
        self.banks += 1


@dataclass
class Lair(Quest):
    """Strike every monster: twice each, and once more every third floor."""

    strikes: list[int] = field(default_factory=lambda: [0] * len(BUMPERS))  # on each

    @classmethod
    def asked(cls, floor: int, ease: int, random: Random) -> Self:
        """Return the strikes on each, one fewer every second step of ease."""
        del random
        return cls(max(1, LAIR_FIRST + (floor - 1) // 3 - ease // 2))

    @property
    def text(self) -> str:
        """Return how many strikes on each."""
        return "Clear the lair" + ("" if self.need == 1 else f": {self.need} on each")

    @property
    def count(self) -> int:
        """Return the strikes on the monster struck least."""
        return min(self.strikes)

    def struck(self, monster: int) -> None:
        """Count it against that monster."""
        self.strikes[monster] += 1


@dataclass
class Skill(Quest):
    """Make a given named combo (:mod:`~dungeondelve.delve.combos`), from floor 3."""

    first_floor = 3

    combo: Combo
    shown: int = 0

    @classmethod
    def asked(cls, floor: int, ease: int, random: Random) -> Self:
        """Return one of :data:`SKILLS`, once; a level doesn't ease it."""
        del floor, ease
        return cls(1, random.choice(SKILLS))

    @property
    def text(self) -> str:
        """Return which combo to make."""
        return f"Show your skill: {self.combo.name}"

    @property
    def count(self) -> int:
        """Return the times it's been made."""
        return self.shown

    def made(self, combo: Combo) -> None:
        """Count it, if it's the one asked for."""
        self.shown += combo is self.combo


KINDS: tuple[type[Quest], ...] = (Slay, Runes, Lair, Skill)
"""Every kind of quest a floor may draw."""


def pick(seed: int, floor: int, ease: int = 0) -> Quest:
    """Return floor ``floor``'s quest in the game seeded ``seed``, eased by ``ease``."""
    random = Random(f"{seed}:{floor}")  # noqa: S311 - a game's quests, not a secret  # nosec B311
    kind = random.choice([kind for kind in KINDS if floor >= kind.first_floor])
    return kind.asked(floor, ease, random)
