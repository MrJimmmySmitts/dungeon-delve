"""Starting the game on the desktop: ``python -m dungeondelve`` (or ``DungeonDelve.pyw``).

Options: ``--light`` for the light theme, ``--seed N`` for a set first game.
The save is kept in :func:`~dungeondelve.save.save_dir` (``DUNGEONDELVE_HOME``
to try it with a throwaway one).
"""

from __future__ import annotations

import argparse
import sys

from PySide6.QtWidgets import QApplication

from dungeondelve.desktop.window import TITLE, DelveWindow
from dungeondelve.save import NAME, save_dir


def options(arguments: list[str]) -> argparse.Namespace:
    """Return the options in ``arguments``."""
    parser = argparse.ArgumentParser(prog="dungeondelve", description=TITLE)
    parser.add_argument("--light", action="store_true", help="use the light theme")
    parser.add_argument("--seed", type=int, default=None, help="the first game's seed")
    return parser.parse_args(arguments)


def main(arguments: list[str] | None = None) -> int:
    """Open the game's window and run until it's closed; return the exit status."""
    chosen = options(sys.argv[1:] if arguments is None else arguments)
    app = QApplication.instance() or QApplication(sys.argv[:1])
    app.setApplicationName(TITLE)
    window = DelveWindow(save_dir() / NAME, light=chosen.light, seed=chosen.seed)
    window.show()
    return app.exec()
