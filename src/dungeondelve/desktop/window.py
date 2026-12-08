"""The game's window: arcadeshell's game page, the delver's level, the records, the theme.

The page (the score bar, the field, pausing, the two modes and the best
score) is arcadeshell's :class:`~arcadeshell.qt.page.GamePage`; the save is kept
by a :class:`~dungeondelve.keeper.Keeper`. Beside the title: the delver's
level and experience, **Records** (the bests and the deepest floor), and the theme. What the
game says shows in the status bar.
"""

from __future__ import annotations

from pathlib import Path

from arcadeshell.qt.page import GamePage
from arcadeshell.qt.style import set_kind
from PySide6.QtGui import QCloseEvent, QShowEvent
from PySide6.QtWidgets import QLabel, QMainWindow, QMessageBox, QPushButton, QVBoxLayout, QWidget

from dungeondelve.desktop.style import stylesheet
from dungeondelve.keeper import Keeper
from dungeondelve.palette import DARK, LIGHT
from dungeondelve.spec import SPEC
from dungeondelve.words import delver_text, record_lines

SAID_MS = 8000  # how long the status bar shows what's said
TITLE = "Dungeon Delve"


class DelveWindow(QMainWindow):
    """Dungeon Delve, in a window of its own; the save is kept at ``path``."""

    def __init__(self, path: Path, *, light: bool = False, seed: int | None = None) -> None:
        """Open the save at ``path`` and put a game on the page (from ``seed``, or random)."""
        super().__init__()
        self.setWindowTitle(TITLE)
        self.resize(1000, 800)
        self.statusBar()  # (the keeper may have something to say at once)
        self.keeper = Keeper(path, LIGHT if light else DARK, self.say, self.show_delver)
        inside = QWidget()
        inside.setObjectName("dungeondelve")
        layout = QVBoxLayout(inside)
        layout.setContentsMargins(20, 16, 20, 8)
        self.page = GamePage(self.keeper, self.quit, "Quit")
        self.page.back.setToolTip("Close the game (Esc)")
        layout.addWidget(self.page)
        self.setCentralWidget(inside)

        self.delver = QLabel("")
        self.delver.setObjectName("delver")
        self.records = QPushButton("Records")
        set_kind(self.records, kind="secondary", size="small")
        self.records.setToolTip("Your best scores, and the deepest floor reached")
        self.records.clicked.connect(lambda _checked=False: self.show_records())
        self.theme = QPushButton("")
        set_kind(self.theme, kind="secondary", size="small")
        self.theme.clicked.connect(lambda _checked=False: self.toggle_theme())
        for widget in (self.delver, self.records, self.theme):
            self.page.extras.addWidget(widget)
        self._restyle()
        self.page.play(SPEC, seed)
        self.show_delver()

    def quit(self) -> None:
        """Close the window (Quit, or Esc)."""
        self.close()

    def say(self, message: str) -> None:
        """Show ``message`` in the status bar for a while."""
        self.statusBar().showMessage(message, SAID_MS)

    def show_delver(self) -> None:
        """Show the delver's level and experience."""
        self.delver.setText(delver_text(self.keeper.progress))

    def show_records(self) -> QMessageBox:
        """Show the best scores and the deepest floor reached, until OK; return the box."""
        box = QMessageBox(self)
        box.setWindowTitle("Records")
        box.setText("\n".join(record_lines(self.keeper.save)))
        box.exec()
        return box

    def toggle_theme(self) -> None:
        """Swap between the dark theme and the light one."""
        self.keeper.colours = DARK if self.keeper.colours is LIGHT else LIGHT
        self._restyle()

    def _restyle(self) -> None:
        colours = self.keeper.colours
        self.setStyleSheet(stylesheet(colours))
        self.theme.setText("Dark" if colours is LIGHT else "Light")
        self.theme.setToolTip(f"Use the {self.theme.text().lower()} theme")
        self.page.view.update()

    def showEvent(self, event: QShowEvent) -> None:  # noqa: N802 - Qt's name
        """Hand the keyboard to the game once the window shows."""
        super().showEvent(event)
        self.page.opened()

    def closeEvent(self, event: QCloseEvent) -> None:  # noqa: N802 - Qt's name
        """Stop the game's clock as the window closes."""
        self.page.closing()
        super().closeEvent(event)
