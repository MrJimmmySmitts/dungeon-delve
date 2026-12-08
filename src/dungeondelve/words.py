"""What the game says: a finished game, the delver's level, the records (no toolkit)."""

from __future__ import annotations

from dungeondelve.ledger import Finished
from dungeondelve.modes import CLASSIC, DELVE
from dungeondelve.progress import Progress
from dungeondelve.save import Save


def finished_text(done: Finished) -> str:
    """Return what's said when a delve, or a classic game, ends."""
    if done.mode == CLASSIC:
        said = f"{done.score:,} points"
    else:
        said = f"The party reached floor {done.floor}: {done.score:,} points"
    if done.new_best:
        said += ", your best yet!"
    else:
        said += f". Your best is {done.best_before:,}."
    if done.xp:
        said += f" +{done.xp} XP."
    if done.levelled:
        said += f" You reached level {done.level_after}!"
    return said


def delver_text(progress: Progress) -> str:
    """Return the delver's level and how far into the next, such as ``Delver 3 · 4/6 XP``."""
    if progress.top:
        return f"Delver {progress.level} · as seasoned as a delver gets"
    into, needed = progress.into
    return f"Delver {progress.level} · {into}/{needed} XP"


def record_lines(save: Save) -> tuple[str, ...]:
    """Return the best scores, games played, the deepest floor and the floors, a line each."""
    delves = save.played.get(DELVE, 0)
    classic = save.played.get(CLASSIC, 0)
    return (
        f"Delve: best {save.best.get(DELVE, 0):,}, {delves:,} delves",
        f"Classic: best {save.best.get(CLASSIC, 0):,}, {classic:,} games",
        f"Deepest floor reached: {save.deepest:,}",
        f"Floors gone down: {save.floors:,}",
    )
