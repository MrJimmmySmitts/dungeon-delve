"""How the dungeon looks: monsters, runes, spiked walls and the stairs (no toolkit)."""

from __future__ import annotations

from typing import Any

from arcadekit.collide import Box as Block
from arcadekit.collide import Post, Solid
from arcadekit.vector import Vec
from ballkit.holes import Hole
from ballkit.tablelook import TableLook, centred, spikes, usual
from ballkit.tables import Bumper, Sling
from hudkit.place import Box, Place
from hudkit.showing import Dots, Words
from sketchkit.palette import mix
from sketchkit.sketch import Sketch

from dungeondelve.table import MIDDLE, NOTE_Y, TABLE

STEPS = (-0.4, 0.0, 0.4)  # the bars of the door, and the steps down past it
SAVER = Box(MIDDLE - 0.35, 32.75, 0.7, 0.7)  # the ball saver's light, in the drain


class DungeonLook(TableLook):
    """The engine's look, with the dungeon's own pieces."""

    def kick_colour(self, sketch: Sketch) -> str:
        """Return a spiked wall's colour."""
        return sketch.colours.red

    def sling(self, sketch: Sketch, sling: Sling) -> None:
        """Draw a spiked wall: teeth along its face."""
        super().sling(sketch, sling)
        for root, point in spikes(sling, 4, 0.45):
            sketch.line(root, point, colour=sketch.colours.red, width=sketch.pixels(0.1))

    def bumper(self, sketch: Sketch, bumper: Bumper, lit: bool) -> None:
        """Draw a monster: a ball with two eyes."""
        red, size = sketch.colours.red, bumper.radius
        fill = red if lit else mix(red, sketch.colours.surface, 0.6)
        sketch.circle(bumper.centre, size, fill=fill, line=red)
        for side in (-1, 1):
            eye = bumper.centre + Vec(side * size * 0.38, -size * 0.2)
            sketch.circle(eye, 0.22, fill=sketch.colours.text)

    def target(self, sketch: Sketch, target: Block, lit: bool) -> None:
        """Draw a rune, which glows once it's lit."""
        purple = sketch.colours.purple
        width, height = target.right - target.left, target.bottom - target.top
        fill = purple if lit else None
        sketch.box(target.left, target.top, width, height, fill=fill, line=purple)

    def own(self, sketch: Sketch, solid: Solid) -> None:
        """Draw the door at the stairs, barred."""
        super().own(sketch, solid)
        assert isinstance(solid, Post)  # (the door is all there is)
        for x in STEPS:
            top, bottom = solid.centre + Vec(x, -0.75), solid.centre + Vec(x, 0.75)
            sketch.line(top, bottom, colour=sketch.colours.amber, width=sketch.pixels(0.08))

    def hole(self, sketch: Sketch, hole: Hole) -> None:
        """Draw the stairs open: steps going down into the dark."""
        super().hole(sketch, hole)
        for y in STEPS:
            half = hole.radius * (0.8 - abs(y) * 0.6)
            left, right = hole.centre + Vec(-half, y), hole.centre + Vec(half, y)
            sketch.line(left, right, colour=sketch.colours.primary, width=sketch.pixels(0.08))


def where(game: Any) -> str:
    """Return the floor, and where it is if that has a name."""
    name = game.place.name
    return f"Floor {game.floor}" + (f" · {name}" if name else "")


def asked(game: Any) -> str:
    """Return the floor's quest and how far it's got."""
    quest = game.quest
    return "The stairs are open" if quest.done else f"{quest.text} · {quest.got}/{quest.need}"


LOOK = DungeonLook((
    *usual(TABLE, NOTE_Y),
    Words("floor", centred(MIDDLE, 15.6, 0.99), where,
          lambda _game, colours: colours.muted),
    Words("quest", centred(MIDDLE, 16.8, 0.77), asked, lambda _game, colours: colours.faint),
    Dots("saver", Place.fixed(SAVER), lambda game: int(game.saving and not game.over),
         lambda _game, colours: colours.green),
))  # fmt: skip
