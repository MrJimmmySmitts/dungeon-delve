"""Dungeon Delve as arcadeshell's screens show it: :data:`SPEC` (no toolkit).

One :class:`~arcadeshell.spec.GameSpec` for the desktop and the phone: the two
modes, the drawing, the keys, the halves of the table and the buttons under it,
and how to play. An app that brings the game into its own (with its own key,
name or level) makes a copy with :func:`dataclasses.replace`.
"""

from __future__ import annotations

from collections.abc import Mapping

from arcadekit.core import Control
from arcadeshell.spec import GameSpec, TouchButton

from dungeondelve.drawing.game import draw_game
from dungeondelve.drawing.table import NOTE_Y, waiting
from dungeondelve.modes import MODES, make

KEYS: Mapping[str, Control] = {
    "Left": Control.LEFT,
    "A": Control.LEFT,
    "Z": Control.LEFT,
    "Right": Control.RIGHT,
    "D": Control.RIGHT,
    "Slash": Control.RIGHT,
    "Down": Control.ACTION,
    "S": Control.ACTION,
    "Return": Control.ACTION,  # once a game is over, Enter starts a new one
    "Enter": Control.ACTION,
    "Up": Control.UP,
    "W": Control.UP,
}
"""The flippers on either side of the keyboard, the plunger below, a nudge above."""

CONTROLS = (
    "← and → (or Z and /) flip  ·  hold ↓ or Enter to pull the plunger, let go to launch"
    "  ·  ↑ nudges (not too often)"
)
"""How to play, on the desktop."""
TOUCH_HELP = (
    "Hold the left or right half of the table to flip that flipper; two fingers hold both.",
    "Hold Launch to pull the plunger back, and let go to launch.",
    "Tap Nudge to nudge the table, but not too often or it tilts.",
    "Delve: the bumpers are monsters, the targets on the left runes and the slingshots"
    " spiked walls. Do the floor's quest, shown under the monsters, to open the stairs at"
    " the top, and drop the ball down them to go a floor deeper. Everything scores more"
    " the deeper you are.",
    "Shots one after another, each within three seconds, make combos: three different"
    " monsters (Ambush), one monster three times (Smite), the three runes (Warding), a"
    " spiked wall then a monster (Charge), a rune then the stairs (Descent).",
    "Classic: the old table. Light the three targets to raise the multiplier.",
    "Floors gone down raise your level, which helps: a ball saver after each launch,"
    " easier quests, and at level 8 a fourth ball.",
)
"""How to play, on the phone."""

SPEC = GameSpec(
    key="dungeondelve",
    name="Dungeon Delve",
    make=make,
    draw=draw_game,
    icon="⚔️",
    ready="Hold ↓ or Enter to pull the plunger, then let go",
    waiting=waiting,
    variants=MODES,
    banner_at=NOTE_Y,
    controls=CONTROLS,
    keys=KEYS,
    touch_help=TOUCH_HELP,
    touch_ready="Hold Launch to pull the plunger, then let go",
    halves=True,
    buttons=(TouchButton("Launch", Control.ACTION, hold=True), TouchButton("Nudge", Control.UP)),
)
"""The dungeon, Delve first."""
