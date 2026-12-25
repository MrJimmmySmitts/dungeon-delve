"""Dungeon Delve as an app of its own: arcadeshell's :class:`~arcadeshell.app.App`.

The window and the phone's screen are arcadeshell's: this says what's particular to the game
in them, over the save its :class:`~dungeondelve.keeper.Keeper` keeps.
"""

from __future__ import annotations

from arcadeshell.app import App

from dungeondelve.keeper import Keeper
from dungeondelve.palette import DARK, LIGHT
from dungeondelve.save import NAME, save_dir
from dungeondelve.spec import SPEC
from dungeondelve.words import delver_text, record_lines

APP: App[Keeper] = App(
    title="Dungeon Delve",
    name="dungeondelve",
    spec=SPEC,
    light=LIGHT,
    dark=DARK,
    make_host=Keeper,
    save_path=lambda: save_dir() / NAME,
    level_text=lambda keeper: delver_text(keeper.progress),
    record_lines=lambda keeper: record_lines(keeper.save),
    records_tip="Your best scores, and the deepest floor reached",
)
"""Dungeon Delve, standing alone on the desktop and the phone."""
