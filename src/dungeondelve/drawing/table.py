"""What both modes draw alike: the walls, the plunger, the flippers and the ball."""

from __future__ import annotations

from arcadekit.collide import Wall
from arcadekit.flipper import Flipper
from arcadekit.vector import Vec
from sketchkit.sketch import Sketch

from dungeondelve.table import (
    BALL_RADIUS,
    GATE,
    HEIGHT,
    LANE_FLOOR,
    LANE_X,
    MIDDLE,
    PULL_DEPTH,
    TABLE,
    WIDTH,
    Table,
)

WALL_WIDTH = 0.15  # in units
NOTE_Y = 18.5  # where the notes and warnings show
SPARE_Y = 34.6  # spare balls sit below the left slope


def walls(sketch: Sketch, sling: str) -> None:
    """Draw the table's walls (the slingshots' faces in ``sling``, twice as thick)."""
    line = sketch.pixels(WALL_WIDTH)
    for solid in TABLE:
        if isinstance(solid, Wall) and solid.tag != "plunger":
            kicks = solid.tag == "sling"
            colour = sling if kicks else sketch.colours.muted
            sketch.line(solid.a, solid.b, colour=colour, width=line * (2 if kicks else 1))
    sketch.line(GATE.a, GATE.b, colour=sketch.colours.faint, width=line)


def moving(sketch: Sketch, game: Table) -> None:
    """Draw the plunger, the flippers (grey once tilted), the ball and the spare balls."""
    colours = sketch.colours
    face = LANE_FLOOR + game.pull * PULL_DEPTH
    sketch.box(LANE_X, face, WIDTH - LANE_X, HEIGHT - face, fill=colours.track, line=colours.muted)
    flipper_colour = colours.faint if game.on_tilt else colours.primary
    for bar in game.flippers:
        _flipper(sketch, bar, flipper_colour)
    if not game.over:
        sketch.circle(game.ball.position, BALL_RADIUS, fill=colours.text)
    for index in range(max(game.balls - 1, 0)):
        sketch.circle(Vec(1.0 + index * 1.4, SPARE_Y), BALL_RADIUS, fill=colours.muted)


def warning(sketch: Sketch, game: Table) -> bool:
    """Draw TILT or a warning, if there's one; return whether there was."""
    colours = sketch.colours
    size = sketch.points(1.1)
    if game.on_tilt:
        sketch.text(MIDDLE, NOTE_Y, "TILT", colour=colours.red, points=size * 1.6, bold=True)
        return True
    if game.warned:
        sketch.text(MIDDLE, NOTE_Y, "Careful!", colour=colours.amber, points=size, bold=True)
        return True
    return False


def _flipper(sketch: Sketch, bar: Flipper, colour: str) -> None:
    sketch.line(bar.pivot, bar.tip, colour=colour, width=sketch.pixels(2 * bar.radius))


def waiting(game: Table) -> bool:
    """Return whether a ball waits on the plunger, not yet pulled."""
    return game.serving and game.pull == 0 and not game.over
