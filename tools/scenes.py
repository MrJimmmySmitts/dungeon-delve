"""The scenes ``task record`` plays (see ``alloengine.recording``): delves and tables of every sort.

Whole games played by a hand that flips when the ball comes near, with plungers pulled short and
long and a nudge now and then; delves aimed at shot after shot, so that floors, quests, combos and
stairs come thick and fast; each combo by itself, in time and too late; every kind of quest done;
the table tilted; and what every floor asks, by seed and level.
"""

from __future__ import annotations

import random
import sys
from collections.abc import Callable, Iterator, Sequence
from functools import partial
from pathlib import Path
from typing import cast

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tests"))

from alloengine.recording import Look, Scene
from arcadekit.core import STEPS_A_SECOND, Control
from arcadekit.deeds import Deed
from arcadekit.goals import Goal
from arcadekit.vector import Vec
from shots import MONSTERS, RUNES, SHOTS, aim
from sketches import Recorder
from sketchkit.sketch import Sketch

from dungeondelve.classic import Pinball
from dungeondelve.delve import aid, quests
from dungeondelve.delve.combos import MONSTER
from dungeondelve.delve.game import Delve
from dungeondelve.delver import Delver
from dungeondelve.drawing import draw
from dungeondelve.modes import CLASSIC, DELVE, make
from dungeondelve.palette import DARK, LIGHT
from dungeondelve.table import FLIPPERS, LANE_X, MIDDLE

PLAYED, AIMED = 120, 60  # seconds
LEVELS = (1, 2, 3, 5, 8, 13)  # no help, a ball saver, easier quests, ... , a fourth ball
FLIPS = {Control.LEFT: (4.0, MIDDLE), Control.RIGHT: (MIDDLE, 14.5)}  # where each flipper reaches


def state(game: Pinball | Delve) -> str:
    """Return all that's going on, as a player would meet it."""
    ball, nudged = game.ball, game.nudged
    said: list[object] = [
        game.phase.name, game.score, game.balls, game.serving, game.pull, nudged.danger,
        nudged.tilted, nudged.warned, ball.position, ball.velocity,
        [bar.tip for bar in game.flippers], [game.bumper_lit(i) for i in range(len(game.table.bumpers))],
        game.random.getstate()[1][-1],
    ]  # fmt: skip
    if isinstance(game, Delve):
        quest = game.quest
        said += [
            game.floor, game.floor - 1, quest.text, quest.got, quest.need, quest.done,
            sorted(game.lights[0].lit), game.open, game.saving, bool(game.caught), game.shown,
        ]  # fmt: skip
    else:
        said += [sorted(game.lights[0].lit), game.times]
    return repr(said)


def seen(game: Pinball | Delve, *, dark: bool = False) -> Look:
    """Return what's drawn of ``game``."""
    sketch = Recorder(DARK if dark else LIGHT)
    draw(cast(Sketch, sketch), game)
    return Look(repr(sketch.marks))


def onward(game: Pinball | Delve, steps: int) -> Iterator[str | Look]:
    """Play ``steps`` on, saying what's going on in each, till the game's over."""
    for _ in range(steps):
        if game.over:
            return
        game.step()
        yield state(game)
        if game.ticks % 30 == 0 or game.over:
            yield seen(game, dark=game.ticks % 60 == 0)


def played(seed: int, mode: str, level: int) -> Iterator[str | Look]:
    """Play a whole game: pull the plunger, flip as the ball comes, nudge now and then."""
    game, hand = make(seed, mode, Delver(level)), random.Random(seed)
    game.start()
    letting_go = 0
    for step in range(PLAYED * STEPS_A_SECOND):
        if game.over:
            return
        if game.serving:
            if not game.held(Control.ACTION):
                game.press(Control.ACTION)
                letting_go = step + hand.randrange(20, 160)
            elif step >= letting_go:
                game.release(Control.ACTION)
        elif step % 6 == 0:
            _flip(game, hand)
        yield from onward(game, 1)


def _flip(game: Pinball | Delve, hand: random.Random) -> None:
    at = game.ball.position
    for control, (left, right) in FLIPS.items():
        near = left <= at.x < right and -2.2 < at.y - FLIPPERS.middle.y < 2.5
        if near and not game.held(control) and hand.random() < 0.8:
            game.press(control)
        elif not near and game.held(control):
            game.release(control)
    if at.x < LANE_X and hand.random() < 0.01:
        game.press(Control.UP)
        game.release(Control.UP)


def shots(game: Delve, wanted: Sequence[str], apart: float) -> Iterator[str | Look]:
    """Make the shots ``wanted``, ``apart`` seconds from one to the next."""
    for shot in wanted:
        if game.over:
            return
        if not game.caught:
            aim(game, shot)
        yield from onward(game, round(apart * STEPS_A_SECOND))


def aimed(seed: int, level: int) -> Iterator[str | Look]:
    """Delve deep: shot after shot, mostly what the quest wants, some of them too late to chain."""
    game, hand = Delve(seed, level), random.Random(seed)
    while game.ticks < AIMED * STEPS_A_SECOND and not game.over:
        if game.open and hand.random() < 0.5:
            wanted: Sequence[str] = (hand.choice(RUNES), "stairs") if seed % 2 else ("stairs",)
        else:
            wanted = hand.choice(
                (
                    RUNES,
                    MONSTERS,
                    (hand.choice(MONSTERS),) * 3,
                    ("wall", hand.choice(MONSTERS)),
                    (hand.choice(SHOTS),),
                )
            )
        yield from shots(game, wanted, hand.choice((0.2, 0.3, 0.6, 1.2)))
        if hand.random() < 0.05:
            yield from onward(game, 4 * STEPS_A_SECOND)


def combo(wanted: Sequence[str], apart: float) -> Iterator[str | Look]:
    """Make one run of shots, the stairs open, twice over, then see what's left of it."""
    game = Delve(2)
    game.quest = quests.slay(1)
    game.quest.did(Deed(MONSTER, 0))
    yield from shots(game, [*wanted, *wanted], apart)
    yield from onward(game, 3 * STEPS_A_SECOND)


def quest(asks: Callable[[], Goal]) -> Iterator[str | Look]:
    """Work at one kind of quest till it's done, then go down the stairs."""
    game = Delve(5, level=3)
    game.quest = asks()
    hand = random.Random(game.quest.need)
    while not game.open and game.ticks < 40 * STEPS_A_SECOND and not game.over:
        yield from shots(game, [hand.choice((*MONSTERS, *RUNES, "wall"))], 0.35)
    yield from shots(game, ["stairs"], 2.0)


def crypt(seed: int, level: int) -> Iterator[str | Look]:
    """Go down to the crypt, strike all that's there, and on down to the hall again."""
    game = Delve(seed, level)
    for _ in range(2):
        game.quest = quests.slay(1)
        yield from shots(game, ["monster0", "stairs"], 1.2)
    yield from shots(game, [*MONSTERS, "monster3", *RUNES, "wall", "stairs"], 0.5)
    game.quest = quests.slay(1)
    yield from shots(game, ["monster3", "stairs"], 1.2)


def tilted(game: Pinball | Delve, nudges: int) -> Iterator[str | Look]:
    """Nudge the ball ``nudges`` times at once among the monsters, and see it drain."""
    game.start()
    game.serving = False
    game.ball.position = Vec(MIDDLE + 0.2, 7.0)
    for _ in range(nudges):
        game.press(Control.UP)
        game.release(Control.UP)
        yield from onward(game, 10)
    if isinstance(game, Delve) and game.tilted_over:
        yield from shots(game, [*MONSTERS, *RUNES, "wall"], 0.3)
    yield from onward(game, 10 * STEPS_A_SECOND)


def unmoved(asks: Callable[[], Goal]) -> Iterator[str | Look]:
    """Do what a quest asks on a tilted table, where none of it counts."""
    game = Delve(6)
    game.quest = asks()
    game.start()
    game.nudged.tilted = True
    yield from shots(game, [*MONSTERS, *RUNES, "wall", "monster0"], 0.3)


def asked(level: int) -> Iterator[str | Look]:
    """Say what each floor of many games asks of a delver of ``level``."""
    yield repr((aid.balls(level), aid.saver_seconds(level), aid.ease(level)))
    for seed in range(60):
        for floor in range(1, 25):
            found = quests.quest(seed, floor, aid.ease(level))
            yield repr((seed, floor, found.text, found.need, found.got, found.done))


COMBOS = {
    "warding": RUNES,
    "ambush": MONSTERS,
    "smite": ("monster1",) * 3,
    "descent": ("rune1", "stairs"),
    "charge": ("wall", "monster2"),
    "smite, through a spiked wall": ("monster0", "wall", "monster0", "monster0"),
    "a rune twice": ("rune0", "rune0", "rune1"),
    "a rune between": ("monster0", "rune1", "monster1", "monster2"),
}

COUNTED = {"slay": quests.slay, "runes": quests.runes, "lair": quests.lair}

SCENES: dict[str, Scene] = {
    **{f"delve {seed}, level {LEVELS[seed % 6]}":
       partial(played, seed, DELVE, LEVELS[seed % 6]) for seed in range(18)},
    **{f"classic {seed}": partial(played, seed, CLASSIC, 1) for seed in range(8)},
    **{f"aimed {seed}, level {LEVELS[seed % 6]}":
       partial(aimed, seed, LEVELS[seed % 6]) for seed in range(24)},
    **{f"{name}, {apart} s apart": partial(combo, wanted, apart)
       for name, wanted in COMBOS.items() for apart in (0.3, 0.9, 1.2, 2.9, 3.2)},
    **{f"quest: {name} {need}": partial(quest, partial(kind, need))
       for name, kind in COUNTED.items() for need in (1, 2, 5)},
    **{f"quest: {asks.name}": partial(quest, partial(quests.skill, asks)) for asks in quests.SKILLS},
    **{f"the crypt {seed}, level {level}": partial(crypt, seed, level)
       for seed, level in ((1, 1), (2, 5), (3, 8))},
    **{f"delve, {nudges} nudges, level {level}":
       lambda nudges=nudges, level=level: tilted(Delve(4, level), nudges)
       for nudges in (1, 2, 3) for level in (1, 5)},
    **{f"classic, {nudges} nudges": lambda nudges=nudges: tilted(Pinball(4), nudges)
       for nudges in (1, 2, 3)},
    **{f"tilted, quest: {name}": partial(unmoved, partial(kind, 1)) for name, kind in COUNTED.items()},
    **{f"tilted, quest: skill {asks.name}": partial(unmoved, partial(quests.skill, asks))
       for asks in quests.SKILLS},
    **{f"what's asked at level {level}": partial(asked, level) for level in LEVELS},
}  # fmt: skip
"""Every scene, by its name."""
