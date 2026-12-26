"""The places a floor may be, each a table of its own with its way down (no toolkit).

Most floors are the hall, the table Classic is played on. Every third is :data:`CRYPT`, where four
monsters stand round the stairs, the runes are on the right, and there's a spiked wall in their old
place. Both keep the middle clear for the floor's words, and share everything below them.
"""

from __future__ import annotations

from dataclasses import dataclass, replace

from arcadekit.collide import Post
from arcadekit.vector import Vec
from ballkit.holes import Hole
from ballkit.tables import Bank, Bumper, Sling, Table

from dungeondelve.table import BOUNCE, LANE_X, MIDDLE, TABLE


@dataclass(frozen=True)
class Place:
    """A table in the dungeon, and the stairs on it."""

    table: Table
    stairs: Hole
    name: str = ""  # said beside the floor's number, if it has one

    @property
    def door(self) -> Post:
        """Return what's over the stairs until they're open."""
        return Post(self.stairs.centre, self.stairs.radius, "door")


HALL = Place(TABLE, Hole(Vec(MIDDLE, 4.5), 1.0))
CRYPT = Place(
    replace(
        TABLE,
        bumpers=(
            Bumper(Vec(MIDDLE, 3.8), 1.0),
            Bumper(Vec(4.8, 8.0), 1.0),
            Bumper(Vec(13.7, 8.0), 1.0),
            Bumper(Vec(MIDDLE, 12.2), 1.0),
        ),
        slings=(*TABLE.slings, Sling(Vec(0, 13.0), Vec(0, 17.0), Vec(1.6, 17.0), bounce=BOUNCE)),
        banks=(Bank.column(LANE_X - 0.6, (13.0, 15.0, 17.0), 0.6, 1.4, bounce=BOUNCE),),
    ),
    # Between two of the monsters, so nobody's struck on the way in.
    Hole(Vec(MIDDLE, 8.0), 1.0, way=Vec(0.6, 0.8)),
    "The crypt",
)
CRYPT_EVERY = 3


def place_of(floor: int) -> Place:
    """Return where ``floor`` is."""
    return CRYPT if floor % CRYPT_EVERY == 0 else HALL
