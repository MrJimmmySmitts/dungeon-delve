"""Classic: the old table's rules (no toolkit).

Bumpers, slingshots and targets score. Lighting the whole bank of targets raises
:attr:`~ballkit.pinball.PinballGame.times`, which multiplies every score, until the ball drains.
"""

from __future__ import annotations

from ballkit.lights import Lit
from ballkit.pinball import PinballGame

from dungeondelve.table import TABLE

BUMPER_POINTS = 100
SLING_POINTS = 10
TARGET_POINTS = 500
RELIT_POINTS = 50
BANK_POINTS = 5000  # every target lit
MOST_TIMES = 5


class Pinball(PinballGame):
    """One game on the old table."""

    def __init__(self, seed: int) -> None:
        """Start with three balls, the first on the plunger."""
        super().__init__(seed, TABLE)

    def bumped(self, index: int) -> None:
        """Score a bumper."""
        del index
        self.gain(BUMPER_POINTS)

    def slung(self, index: int) -> None:
        """Score a slingshot."""
        del index
        self.gain(SLING_POINTS)

    def target_hit(self, bank: int, index: int, lit: Lit) -> None:
        """Score a target; the last to light raises what everything's worth."""
        del bank, index
        self.gain(RELIT_POINTS if lit is Lit.AGAIN else TARGET_POINTS)
        if lit is Lit.ALL:
            self.gain(BANK_POINTS)
            self.times = min(MOST_TIMES, self.times + 1)

    def drained(self) -> None:
        """Start the next ball with nothing lit or multiplied."""
        self.times = 1
        self.lights[0].clear()
