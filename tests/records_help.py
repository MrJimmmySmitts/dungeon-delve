"""The best scores in a save, as the tests write and read them: a score by mode."""

from __future__ import annotations

from recordkit.board import Board
from recordkit.book import RecordBook
from recordkit.entry import Entry
from recordkit.ranking import Ranking

from dungeondelve.save import Save


def book(scores: dict[str, int]) -> RecordBook:
    """Return records with one game at each mode, scoring ``scores``."""
    records = RecordBook()
    for mode, score in scores.items():
        records.note(mode, Entry(score, 0.0), Ranking.HIGHEST)
    return records


def bests(save: Save) -> dict[str, int]:
    """Return the best score at each mode in ``save``."""
    return {mode: top(board) for mode, board in save.records.boards.items()}


def top(board: Board) -> int:
    """Return the best score on ``board`` (0 if it's empty)."""
    return 0 if board.best is None else board.best.score
