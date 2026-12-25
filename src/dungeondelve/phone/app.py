"""The game on the phone: arcadeshell's screen, from :data:`~dungeondelve.app.APP` (Flet).

Run it with ``flet run`` on ``mobile/src`` (or the APK).
"""

from __future__ import annotations

import flet as ft
from arcadeshell.flet.app import Phone, build

from dungeondelve.app import APP


def main(page: ft.Page) -> Phone:
    """Flet's entry point: the game, full screen."""
    return build(page, APP)
