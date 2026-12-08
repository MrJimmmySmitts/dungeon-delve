"""What the delver's level gives: help, never power (no toolkit).

A higher level never makes the table score more. It saves a ball that drains
soon after its launch (:func:`saver_seconds`), asks a little less of each
quest (:func:`ease`), and at level :data:`FOURTH_BALL_AT` gives a fourth ball
(:func:`balls`).
"""

from __future__ import annotations

SAVER_STEP = 2  # seconds more ball saver for each level past the first
SAVER_MOST = 10
FOURTH_BALL_AT = 8
BALLS = 3


def saver_seconds(level: int) -> int:
    """Return how long after a launch a drained ball is given back (none at level 1)."""
    return min(SAVER_MOST, SAVER_STEP * max(level - 1, 0))


def ease(level: int) -> int:
    """Return how much less the quests ask: one step every second level."""
    return max(level - 1, 0) // 2


def balls(level: int) -> int:
    """Return the balls a game starts with: a fourth from :data:`FOURTH_BALL_AT`."""
    return BALLS + 1 if level >= FOURTH_BALL_AT else BALLS
