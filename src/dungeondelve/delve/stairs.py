"""The stairs down, at the top of the table: a door until the quest is done (no toolkit).

While the floor's quest isn't done the stairs are a closed door, a post the ball
bounces off. Once it's done they're an open hole: a ball rolling over it
(:func:`over`) is caught, held a moment while the party goes down, and kicked
back out below it (:func:`kick_out`).
"""

from __future__ import annotations

from random import Random

from arcadekit.collide import Post
from arcadekit.core import STEP
from arcadekit.vector import Vec

from dungeondelve.table import BALL_RADIUS, MIDDLE

CENTRE = Vec(MIDDLE, 4.5)
RADIUS = 1.0
DOOR = Post(CENTRE, RADIUS, tag="stairs")
HOLD_SECONDS = 1.0  # how long the ball stays down the hole
OUT_SPEED = 14.0  # units a second, down the table
OUT_SIDEWAYS = 4.0


def over(position: Vec) -> bool:
    """Return whether a ball at ``position`` has dropped into the open stairs."""
    return (position - CENTRE).length < RADIUS


def kick_out(random: Random) -> tuple[Vec, Vec]:
    """Return where the ball comes back out, just below the stairs, and its velocity a step."""
    sideways = random.uniform(-OUT_SIDEWAYS, OUT_SIDEWAYS)
    return CENTRE + Vec(0, RADIUS + BALL_RADIUS + 0.1), Vec(sideways, OUT_SPEED) * STEP
