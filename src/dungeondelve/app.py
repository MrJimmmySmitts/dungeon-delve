"""Dungeon Delve as an app of its own: :data:`APP`, for the window and the phone's screen."""

from __future__ import annotations

from dataclasses import replace

from alloengine.alone import alone

from dungeondelve.palette import DARK, LIGHT
from dungeondelve.progress import PROGRESSION
from dungeondelve.spec import SPEC

APP = replace(
    alone(SPEC, LIGHT, DARK, progression=PROGRESSION),
    records_tip="Your best scores, and the deepest floor reached",
)
