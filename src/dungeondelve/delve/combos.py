"""The named combos, described: :data:`COMBOS` (no toolkit).

Each shot within three seconds of the last keeps the chain going (:func:`chain`). A spiked wall
keeps it going too, but never breaks a combo. The first here to be made is the one that counts.
"""

from __future__ import annotations

from arcadekit.combos import Chain, Different, InOrder, Same

MONSTER, RUNE, WALL, STAIRS = "monster", "rune", "spiked wall", "stairs"
"""The kinds of shot there are."""

WARDING = Different("Warding", 5000, RUNE, 3)
AMBUSH = Different("Ambush", 3000, MONSTER, 3)
SMITE = Same("Smite", 1500, MONSTER, 3)
DESCENT = InOrder("Descent", 2000, (RUNE, STAIRS))
CHARGE = InOrder("Charge", 1000, (WALL, MONSTER), within=1)
COMBOS = (WARDING, AMBUSH, SMITE, DESCENT, CHARGE)
"""Each named combo and its bonus, the hardest first."""


def chain() -> Chain:
    """Return a new chain of shots, watching for them all."""
    return Chain(COMBOS, seconds=3, passing=(WALL,))
