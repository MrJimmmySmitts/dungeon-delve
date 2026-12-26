"""Dungeon Delve as arcadeshell's screens show it: :data:`SPEC` (no toolkit).

One for the desktop and the phone: its two modes, the drawing, and how to play; the keys and the
buttons are the engine's for any game of pinball. An app that brings the game into its own (with
its own key, name or level) makes a copy with :func:`dataclasses.replace`.
"""

from __future__ import annotations

from alloengine.pinball import pinball_spec

from dungeondelve.drawing import draw
from dungeondelve.drawing.delve import LOOK
from dungeondelve.modes import MODES, make
from dungeondelve.table import NOTE_Y

TOUCH_HELP = (
    "Hold the left or right half of the table to flip that flipper; two fingers hold both.",
    "Hold Launch to pull the plunger back, and let go to launch.",
    "Tap Nudge to nudge the table, but not too often or it tilts.",
    "Delve: the bumpers are monsters, the targets on the left runes and the slingshots"
    " spiked walls. Do the floor's quest, shown under the monsters, to open the stairs at"
    " the top, and drop the ball down them to go a floor deeper. Everything scores more"
    " the deeper you are.",
    "Every third floor is the crypt, a table of its own: four monsters round the stairs, the"
    " runes on the right, and another spiked wall on the left.",
    "Shots one after another, each within three seconds, make combos: three different"
    " monsters (Ambush), one monster three times (Smite), the three runes (Warding), a"
    " spiked wall then a monster (Charge), a rune then the stairs (Descent).",
    "Classic: the old table. Light the three targets to raise the multiplier.",
    "Floors gone down raise your level, which helps: a ball saver after each launch,"
    " easier quests, and at level 8 a fourth ball.",
)
"""How to play, on the phone."""

SPEC = pinball_spec(
    "dungeondelve",
    "Dungeon Delve",
    make,
    LOOK,
    draw=draw,  # in the look of its mode
    icon="⚔️",
    banner_at=NOTE_Y,
    variants=MODES,
    touch_help=TOUCH_HELP,
)
"""The dungeon, Delve first."""
