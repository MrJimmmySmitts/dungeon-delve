"""Delve: down a dungeon, floor after floor (no toolkit).

The bumpers are monsters, the targets on the left runes, and the slingshots spiked walls. Each
floor has a quest (:mod:`~dungeondelve.delve.quests`). Doing it opens the stairs at the top, a door
until then, and a ball dropped down them takes the party a floor deeper, where the table may be
another (:mod:`~dungeondelve.delve.places`). Everything scores times
the floor, which carries over from ball to ball. Named combos (:mod:`~dungeondelve.delve.combos`)
score a bonus.

The delver's level only helps (:mod:`~dungeondelve.delve.aid`): a ball saver after each launch,
easier quests, a fourth ball.
"""

from __future__ import annotations

from collections.abc import Sequence

from arcadekit.collide import Hit, Solid
from arcadekit.combos import Combo
from arcadekit.deeds import Deed
from ballkit.holes import Hole
from ballkit.lights import Lit
from ballkit.pinball import PinballGame

from dungeondelve.delve import aid
from dungeondelve.delve.combos import MONSTER, RUNE, STAIRS, WALL, chain
from dungeondelve.delve.places import place_of
from dungeondelve.delve.quests import ALL_RUNES, COMBO, quest

MONSTER_POINTS = 100
SPIKE_POINTS = 10
RUNE_POINTS = 500
RELIT_POINTS = 50
WARD_POINTS = 2000  # all three runes lit
DOOR_POINTS = 25  # the closed stairs
FLOOR_POINTS = 1000  # going down, times the floor left


class Delve(PinballGame):
    """One delve, by a delver of ``level``."""

    def __init__(self, seed: int, level: int = 1) -> None:
        """Start on the first floor, with the help ``level`` gives."""
        self.place = place_of(1)
        super().__init__(seed, self.place.table, balls=aid.balls(level))
        self.level = level
        self.chain = chain()
        self.quest = quest(seed, 1, aid.ease(level))

    @property
    def floor(self) -> int:
        """Return the floor the party's on, from 1: what everything's multiplied by."""
        return self.times

    @property
    def open(self) -> bool:
        """Return whether the stairs down are open."""
        return self.quest.done

    # ----- what each part of the table is worth -----

    def bumped(self, index: int) -> None:
        """Strike a monster."""
        self.gain(MONSTER_POINTS)
        self._shot(Deed(MONSTER, index))

    def slung(self, index: int) -> None:
        """Hit a spiked wall."""
        del index
        self.gain(SPIKE_POINTS)
        self._shot(Deed(WALL))

    def target_hit(self, bank: int, index: int, lit: Lit) -> None:
        """Light a rune; the last to light wards the floor."""
        del bank
        self.gain(RELIT_POINTS if lit is Lit.AGAIN else RUNE_POINTS)
        if lit is Lit.ALL:
            self.gain(WARD_POINTS)
            self._shot(Deed(RUNE, index), Deed(ALL_RUNES))
        else:
            self._shot(Deed(RUNE, index))

    def touched(self, hit: Hit) -> None:
        """Knock at the door."""
        if hit.solid.tag == self.place.door.tag:
            self.gain(DOOR_POINTS)

    # ----- the stairs -----

    def extras(self) -> Sequence[Solid]:
        """Return the door, while it's shut."""
        return () if self.open else (self.place.door,)

    def holes(self) -> Sequence[Hole]:
        """Return the stairs, once they're open."""
        return (self.place.stairs,) if self.open else ()

    def fell(self, hole: Hole) -> None:
        """Go down a floor, with a quest of its own and its runes unlit, wherever it is."""
        del hole
        self.save_for(0)
        self.gain(FLOOR_POINTS)
        combo = self._chained(Deed(STAIRS))
        self.times += 1
        self.quest = quest(self.seed, self.floor, aid.ease(self.level))
        self.place = place_of(self.floor)
        self.go_to(self.place.table, self.place.stairs)
        self.say(f"{combo.name}! Floor {self.floor}" if combo else f"Floor {self.floor}")

    # ----- the ball saver -----

    def launched(self) -> None:
        """Save the ball for as long as the level gives."""
        self.save_for(aid.saver_seconds(self.level))

    def given_back(self) -> None:
        """Say that it was."""
        self.say("Saved!")

    # ----- the quest and the combos -----

    def _shot(self, shot: Deed, *also: Deed) -> None:
        """Count ``shot`` towards the quest and a combo, and what ``also`` came of it."""
        if self.tilted_over:
            return
        shut = not self.open
        for deed in (*also, shot):
            self.quest.did(deed)
        combo = self._chained(shot)
        if combo:
            self.quest.did(Deed(COMBO, combo.name))
            self.say(combo.name)
        if shut and self.open:
            self.also("The stairs open")

    def _chained(self, shot: Deed) -> Combo | None:
        """Add ``shot`` to the chain; score and return the combo it makes."""
        combo = self.chain.did(shot, self.ticks)
        if combo:
            self.gain(combo.worth)
        return combo
