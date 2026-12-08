"""Named combos: shots made one after another, each soon after the last (no toolkit).

A :class:`Chain` hears each shot (:func:`monster`, :func:`rune`, :data:`WALL`,
:data:`STAIRS`). A shot more than :data:`WITHIN` seconds after the last starts
a new chain. A spiked wall keeps the chain going but is skipped over by the
combos, so it never breaks one; only Charge looks at it. When the shots end in
a combo, the chain names it and starts afresh:

* **Warding**: the three runes, one after another.
* **Ambush**: three different monsters, one after another.
* **Smite**: the same monster three times.
* **Descent**: a rune, then down the open stairs.
* **Charge**: a spiked wall, then a monster within :data:`CHARGE_WITHIN` seconds.

Each scores :data:`BONUS` times the floor (Descent, twice the floor's bonus).
"""

from __future__ import annotations

from arcadekit.core import STEPS_A_SECOND

WITHIN = 3.0  # seconds from one shot to the next
CHARGE_WITHIN = 1.0  # seconds from the spiked wall to the monster
WALL = "wall"
STAIRS = "stairs"

WARDING = "Warding"
AMBUSH = "Ambush"
SMITE = "Smite"
DESCENT = "Descent"
CHARGE = "Charge"
BONUS = {WARDING: 5000, AMBUSH: 3000, SMITE: 1500, CHARGE: 1000}
"""Each combo's bonus on the first floor (Descent's is the floor's own)."""


def monster(index: int) -> str:
    """Return the shot for striking monster ``index``."""
    return f"monster{index}"


def rune(index: int) -> str:
    """Return the shot for hitting rune ``index``."""
    return f"rune{index}"


class Chain:
    """The shots made one after another, so far."""

    def __init__(self) -> None:
        """Start with no shots."""
        self.shots: list[str] = []
        self.last = 0  # the tick of the last shot

    def shot(self, shot: str, tick: int) -> str:
        """Hear ``shot`` at ``tick``; return the combo it makes, or ``""``."""
        since = tick - self.last
        if self.shots and since > WITHIN * STEPS_A_SECOND:
            self.shots = []
        self.shots.append(shot)
        self.last = tick
        combo = self._named(since <= CHARGE_WITHIN * STEPS_A_SECOND)
        if combo:
            self.shots = []
        return combo

    def _named(self, quick: bool) -> str:
        shots = [shot for shot in self.shots if shot != WALL]
        last = shots[-3:]
        if len(last) == 3:
            if all(s.startswith("rune") for s in last) and len(set(last)) == 3:
                return WARDING
            if all(s.startswith("monster") for s in last):
                if len(set(last)) == 3:
                    return AMBUSH
                if len(set(last)) == 1:
                    return SMITE
        if shots[-2:-1] and shots[-1] == STAIRS and shots[-2].startswith("rune"):
            return DESCENT
        if quick and self.shots[-2:-1] == [WALL] and self.shots[-1].startswith("monster"):
            return CHARGE
        return ""
