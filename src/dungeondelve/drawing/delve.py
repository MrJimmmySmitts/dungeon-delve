"""The dungeon drawn: monsters, runes, spiked walls, the stairs, the floor and its quest.

Plain shapes for now (no art yet): a monster is a ball with two eyes, a rune a
box that glows when lit, a spiked wall the slingshot with teeth, and the stairs
a barred door until they open into a dark hole with steps.
"""

from __future__ import annotations

from arcadekit.collide import Box, Post, Wall
from arcadekit.vector import Vec
from sketchkit.palette import mix
from sketchkit.sketch import Sketch

from dungeondelve.delve import stairs
from dungeondelve.delve.game import Delve
from dungeondelve.drawing.table import NOTE_Y, moving, walls, warning
from dungeondelve.table import FLIPPER_Y, HEIGHT, MIDDLE, TABLE, WIDTH

TEETH = 4  # on each spiked wall
TOOTH = 0.45  # how far a tooth sticks out
EYE = 0.22
FLOOR_Y = 15.6  # where the floor and its quest show, under the monsters
QUEST_Y = 16.8
SAVER_Y = FLIPPER_Y + 2.6
SAVER_RADIUS = 0.35


def draw(sketch: Sketch, game: Delve) -> None:
    """Draw the dungeon, the ball, and what's going on."""
    colours = sketch.colours
    sketch.frame(0, 0, WIDTH, HEIGHT)
    walls(sketch, colours.red)
    for solid in TABLE:
        if isinstance(solid, Post):
            _monster(sketch, solid, game.lit_bumper(int(solid.tag.removeprefix("bumper"))))
        elif isinstance(solid, Box):
            _rune(sketch, solid, int(solid.tag.removeprefix("target")) in game.runes)
        elif isinstance(solid, Wall) and solid.tag == "sling":
            _teeth(sketch, solid)
    _stairs(sketch, game)
    _words(sketch, game)
    if game.saving and not game.over:
        sketch.circle(Vec(MIDDLE, SAVER_Y), SAVER_RADIUS, fill=colours.green)
    if not game.down:
        moving(sketch, game)


def _monster(sketch: Sketch, post: Post, struck: bool) -> None:
    colours = sketch.colours
    fill = colours.red if struck else mix(colours.red, colours.surface, 0.6)
    sketch.circle(post.centre, post.radius, fill=fill, line=colours.red)
    for side in (-1, 1):
        eye = post.centre + Vec(side * post.radius * 0.38, -post.radius * 0.2)
        sketch.circle(eye, EYE, fill=colours.text)


def _rune(sketch: Sketch, box: Box, lit: bool) -> None:
    colours = sketch.colours
    width, height = box.right - box.left, box.bottom - box.top
    fill = colours.purple if lit else None
    sketch.box(box.left, box.top, width, height, fill=fill, line=colours.purple)


def _teeth(sketch: Sketch, face: Wall) -> None:
    along = face.b - face.a
    out = Vec(along.y, -along.x) * (1 / along.length)  # away from the slingshot
    if out.dot(Vec(MIDDLE, 0) - Vec(face.a.x, 0)) < 0:
        out = out * -1
    width = sketch.pixels(0.1)
    for index in range(TEETH):
        root = face.a + along * ((index + 0.5) / TEETH)
        sketch.line(root, root + out * TOOTH, colour=sketch.colours.red, width=width)


def _stairs(sketch: Sketch, game: Delve) -> None:
    colours = sketch.colours
    centre, radius = stairs.CENTRE, stairs.RADIUS
    if not game.open:
        sketch.circle(centre, radius, fill=colours.raised, line=colours.amber)
        width = sketch.pixels(0.08)
        for x in (-0.4, 0.0, 0.4):
            top, bottom = centre + Vec(x, -radius * 0.75), centre + Vec(x, radius * 0.75)
            sketch.line(top, bottom, colour=colours.amber, width=width)
        return
    hole = min(colours.text, colours.shadow, key=_brightness)  # dark in either theme
    sketch.circle(centre, radius, fill=hole, line=colours.primary)
    width = sketch.pixels(0.08)
    for step in (-0.4, 0.0, 0.4):
        half = radius * (0.8 - abs(step) * 0.6)
        left, right = centre + Vec(-half, step), centre + Vec(half, step)
        sketch.line(left, right, colour=colours.primary, width=width)


def _brightness(colour: str) -> int:
    """Return how bright ``colour`` (``#RRGGBB``) is: its red, green and blue added."""
    return sum(int(colour[i : i + 2], 16) for i in (1, 3, 5))


def _words(sketch: Sketch, game: Delve) -> None:
    colours = sketch.colours
    size = sketch.points(1.1)
    if not warning(sketch, game) and game.shown:
        sketch.text(MIDDLE, NOTE_Y, game.shown, colour=colours.primary, points=size, bold=True)
    sketch.text(MIDDLE, FLOOR_Y, f"Floor {game.floor}", colour=colours.muted, points=size * 0.9)
    quest = game.quest
    said = "The stairs are open" if quest.done else f"{quest.text} · {quest.got}/{quest.need}"
    sketch.text(MIDDLE, QUEST_Y, said, colour=colours.faint, points=size * 0.7)
