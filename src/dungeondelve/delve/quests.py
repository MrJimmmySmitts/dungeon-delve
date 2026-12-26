"""What a floor may ask, described: :data:`ASKS`, and :func:`quest` for a floor's (no toolkit)."""

from __future__ import annotations

from arcadekit.combos import Combo
from arcadekit.deeds import Deed
from arcadekit.goals import Amount, Ask, Count, Each, Goal, drawn

from dungeondelve.delve.combos import AMBUSH, CHARGE, MONSTER, SMITE, WARDING
from dungeondelve.table import TABLE

ALL_RUNES, COMBO = "all the runes", "combo"
"""What a quest hears of besides the shots: every rune lit, and a combo made."""

SKILLS = (AMBUSH, SMITE, WARDING, CHARGE)
"""The combos a quest may ask for (Descent needs the stairs open already)."""


def slay(need: int) -> Goal:
    """Strike the monsters, any of them."""
    return Count(need, f"Slay {need} monsters", MONSTER)


def runes(need: int) -> Goal:
    """Light all three runes."""
    return Count(need, "Light the runes" + (f" {need} times" if need > 1 else ""), ALL_RUNES)


def lair(need: int) -> Goal:
    """Strike every monster."""
    said = "Clear the lair" + (f": {need} on each" if need > 1 else "")
    return Each(need, said, MONSTER, range(len(TABLE.bumpers)))


def skill(combo: Combo) -> Goal:
    """Make a given combo."""
    return Count(1, f"Show your skill: {combo.name}", Deed(COMBO, combo.name))


ASKS = (
    Ask(lambda need, _random: slay(need), Amount(8, more=2, most=20, least=4, less=2)),
    Ask(lambda need, _random: runes(need), Amount(1, more=1, every=3, most=3, less=1, each=2)),
    Ask(lambda need, _random: lair(need), Amount(2, more=1, every=3, less=1, each=2)),
    Ask(lambda _need, random: skill(random.choice(SKILLS)), first=3),
)


def quest(seed: int, floor: int, ease: int = 0) -> Goal:
    """Return what ``floor`` asks, ``ease`` steps easier: the same for the same seed and floor."""
    return drawn(ASKS, seed=seed, stage=floor, ease=ease)
