"""The classic drawn: the old table in plain lines and shapes."""

from __future__ import annotations

from arcadekit.collide import Box, Post
from sketchkit.palette import mix
from sketchkit.sketch import Sketch

from dungeondelve.classic import Pinball
from dungeondelve.drawing.table import NOTE_Y, moving, walls, warning
from dungeondelve.table import HEIGHT, MIDDLE, TABLE, WIDTH


def draw(sketch: Sketch, game: Pinball) -> None:
    """Draw the table, the flippers, the plunger, the ball and what's lit."""
    colours = sketch.colours
    sketch.frame(0, 0, WIDTH, HEIGHT)
    walls(sketch, colours.amber)
    for solid in TABLE:
        if isinstance(solid, Post):
            index = int(solid.tag.removeprefix("bumper"))
            lit = game.lit_bumper(index)
            fill = colours.primary if lit else mix(colours.primary, colours.surface, 0.7)
            sketch.circle(solid.centre, solid.radius, fill=fill, line=colours.primary)
        elif isinstance(solid, Box):
            index = int(solid.tag.removeprefix("target"))
            shown = colours.amber if index in game.lit else None
            width, height = solid.right - solid.left, solid.bottom - solid.top
            sketch.box(solid.left, solid.top, width, height, fill=shown, line=colours.amber)
    moving(sketch, game)
    if not warning(sketch, game) and game.multiplier > 1:
        size = sketch.points(1.1)
        sketch.text(
            MIDDLE, NOTE_Y, f"{game.multiplier}×", colour=colours.amber, points=size, bold=True
        )
