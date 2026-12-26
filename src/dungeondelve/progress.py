"""What the game keeps between games when it's an app of its own: :data:`PROGRESSION`.

Each floor gone down is a point of experience; Classic teaches nothing. Levels go up to the one
that gives a fourth ball, past which more would change little. The engine keeps the save
(:class:`alloengine.keeper.Keeper`): this, the records, the games played, the deepest floor reached
and the floors gone down.
"""

from __future__ import annotations

from typing import Any

from alloengine.keeper import Keeper
from alloengine.progress import Most, Noted, PerVariant, Progression, Total
from arcadekit.growth import Levels

from dungeondelve.delve.aid import FOURTH_BALL_AT
from dungeondelve.delve.game import Delve
from dungeondelve.delver import Delver
from dungeondelve.modes import CLASSIC, DELVE


def _reached(game: Any) -> int:
    return game.floor if isinstance(game, Delve) else 0


def _descended(game: Any) -> int:
    return max(_reached(game) - 1, 0)


XP = Total("xp", _descended)
FLOORS = Total("floors", _descended)
DEEPEST = Most("deepest", _reached)
PLAYED = PerVariant("played", lambda _game: 1)
LEVELS = Levels(step=2, top=FOURTH_BALL_AT)
"""Level 2 takes 2, level 3 4 more, level 4 6 more, ..."""


def _says(noted: Noted) -> str:
    score, before = noted.entry.score, noted.best.score if noted.best else 0
    said = f"{score:,} points"
    if noted.variant == DELVE:
        said = f"The party reached floor {_reached(noted.game)}: {said}"
    said += ", your best yet!" if score > before else f". Your best is {before:,}."
    if noted.xp:
        said += f" +{noted.xp} XP."
    return said + (f" You reached level {noted.level}!" if noted.levelled else "")


def _records(keeper: Keeper) -> list[str]:
    def line(name: str, mode: str, games: str) -> str:
        top = keeper.records(keeper.spec, mode).best
        played = PLAYED.at(keeper.save, mode)
        return f"{name}: best {top.score if top else 0:,}, {played:,} {games}"

    return [
        line("Delve", DELVE, "delves"),
        line("Classic", CLASSIC, "games"),
        f"Deepest floor reached: {DEEPEST.total(keeper.save):,}",
        f"Floors gone down: {FLOORS.total(keeper.save):,}",
    ]


PROGRESSION = Progression(
    tallies=(PLAYED, DEEPEST, FLOORS), xp=XP, levels=LEVELS,
    player=lambda keeper: Delver(keeper.progress.level),
    who="Delver", top="as seasoned as a delver gets", says=_says, lines=_records,
    afresh="the party starts afresh", variant_key="mode", older_bests="best",
)  # fmt: skip
