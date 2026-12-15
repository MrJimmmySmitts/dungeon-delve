"""Classic: the old pinball table, its rules unchanged (no toolkit).

Bumpers score 100 and slingshots 10. Lighting the three targets on the left
scores 500 each and 5,000 for the bank, and raises the multiplier (up to 5x)
until the ball drains; a lit target hit again scores 50. Three balls.
"""

from __future__ import annotations

from arcadekit.vector import Vec

from dungeondelve.table import TARGET_TOPS, Table

BUMPER_POINTS = 100
SLING_POINTS = 10
TARGET_POINTS = 500
RELIT_POINTS = 50
BANK_POINTS = 5000
MOST_MULTIPLIER = 5


class Pinball(Table):
    """One game of the classic table."""

    def __init__(self, seed: int) -> None:
        """Start a game: the first ball on the plunger."""
        super().__init__(seed)
        self.lit: set[int] = set()  # targets lit
        self.multiplier = 1

    def hit(self, tag: str, normal: Vec) -> None:
        """Score a bumper, a slingshot that fired, or a target."""
        if tag.startswith("bumper"):
            self.bump(int(tag.removeprefix("bumper")), normal)
            self._add(BUMPER_POINTS)
        elif tag == "sling" and self.sling_fired(normal):
            self._add(SLING_POINTS)
        elif tag.startswith("target"):
            self._target(int(tag.removeprefix("target")))

    def drained(self) -> bool:
        """Put the multiplier and the targets out; the ball is lost."""
        self.multiplier = 1
        self.lit = set()
        return False

    def _target(self, index: int) -> None:
        if index in self.lit:
            self._add(RELIT_POINTS)
            return
        self.lit.add(index)
        self._add(TARGET_POINTS)
        if len(self.lit) == len(TARGET_TOPS):
            self._add(BANK_POINTS)
            self.multiplier = min(MOST_MULTIPLIER, self.multiplier + 1)
            self.lit = set()

    def _add(self, points: int) -> None:
        if not self.on_tilt:
            self.score += points * self.multiplier
