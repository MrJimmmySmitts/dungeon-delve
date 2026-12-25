"""Named combos: shots made one after another, each soon after the last (no toolkit).

Each combo is a :class:`Combo`, one of AlloEngine's rules: always in force, and asked at every shot
whether it's just been made. A new one is a class of its own and a place in :data:`COMBOS`. The
first there to say yes is the one made, so the order counts.

A :class:`Chain` hears each shot (:func:`monster`, :func:`rune`, :data:`WALL`, :data:`STAIRS`). A
shot more than :data:`WITHIN` seconds after the last starts a new chain. A spiked wall keeps the
chain going but is skipped over by the combos (:attr:`Shots.row`), so it never breaks one; only
Charge looks at it. When the shots end in a combo, the chain starts afresh.
"""

from __future__ import annotations

from abc import abstractmethod
from dataclasses import dataclass
from typing import ClassVar

from arcadekit.core import STEPS_A_SECOND
from arcadekit.rules import Rule, Rules

WITHIN = 3.0  # seconds from one shot to the next
CHARGE_WITHIN = 1.0  # seconds from the spiked wall to the monster
MONSTER, RUNE, WALL, STAIRS = "monster", "rune", "wall", "stairs"


def monster(index: int) -> str:
    """Return the shot for striking monster ``index``."""
    return f"{MONSTER}{index}"


def rune(index: int) -> str:
    """Return the shot for hitting rune ``index``."""
    return f"{RUNE}{index}"


@dataclass(frozen=True)
class Shots:
    """The shots of a chain, the last just made."""

    made: tuple[str, ...]
    since: int  # steps from the shot before the last

    @property
    def row(self) -> tuple[str, ...]:
        """Return the shots, the spiked walls skipped over."""
        return tuple(shot for shot in self.made if shot != WALL)

    def three(self, kind: str) -> int:
        """Return how many different ones the last three were, if all were ``kind`` (else 0)."""
        last = self.row[-3:]
        if len(last) < 3 or not all(shot.startswith(kind) for shot in last):
            return 0
        return len(set(last))


class Combo(Rule):
    """A named run of shots, asked at every shot whether it's just been made."""

    name: ClassVar[str]
    bonus: ClassVar[int]  # on the first floor; each scores this times the floor

    @abstractmethod
    def made(self, shots: Shots) -> bool:
        """Return whether ``shots`` end in it."""


class Warding(Combo):
    """The three runes, one after another."""

    name = "Warding"
    bonus = 5000

    def made(self, shots: Shots) -> bool:
        """Return whether the last three were different runes."""
        return shots.three(RUNE) == 3


class Ambush(Combo):
    """Three different monsters, one after another."""

    name = "Ambush"
    bonus = 3000

    def made(self, shots: Shots) -> bool:
        """Return whether the last three were different monsters."""
        return shots.three(MONSTER) == 3


class Smite(Combo):
    """The same monster three times."""

    name = "Smite"
    bonus = 1500

    def made(self, shots: Shots) -> bool:
        """Return whether the last three were one monster."""
        return shots.three(MONSTER) == 1


class Descent(Combo):
    """A rune, then down the open stairs."""

    name = "Descent"
    bonus = 2000  # twice what going down scores by itself

    def made(self, shots: Shots) -> bool:
        """Return whether the last two were a rune and the stairs."""
        last = shots.row[-2:]
        return len(last) == 2 and last[0].startswith(RUNE) and last[1] == STAIRS


class Charge(Combo):
    """A spiked wall, then a monster at once."""

    name = "Charge"
    bonus = 1000

    def made(self, shots: Shots) -> bool:
        """Return whether a monster was struck soon enough after a spiked wall."""
        last = shots.made[-2:]
        soon = shots.since <= CHARGE_WITHIN * STEPS_A_SECOND
        return soon and len(last) == 2 and last[0] == WALL and last[1].startswith(MONSTER)


WARDING, AMBUSH, SMITE, DESCENT, CHARGE = Warding(), Ambush(), Smite(), Descent(), Charge()
COMBOS: Rules[Combo] = Rules((WARDING, AMBUSH, SMITE, DESCENT, CHARGE))
"""Every combo, in the order they're asked."""


class Chain:
    """The shots made one after another, so far."""

    def __init__(self) -> None:
        """Start with no shots."""
        self.shots: list[str] = []
        self.last = 0  # the tick of the last shot

    def shot(self, shot: str, tick: int) -> Combo | None:
        """Hear ``shot`` at ``tick``; return the combo it makes, if any."""
        since = tick - self.last
        if since > WITHIN * STEPS_A_SECOND:
            self.shots = []
        self.shots.append(shot)
        self.last = tick
        shots = Shots(tuple(self.shots), since)
        made = next((combo for combo in COMBOS if combo.made(shots)), None)
        if made:
            self.shots = []
        return made
