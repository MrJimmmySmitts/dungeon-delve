"""Delve: down a dungeon, floor after floor, on one table (no toolkit).

The bumpers are monsters, the targets on the left runes, and the slingshots
spiked walls. Each floor has a quest (:mod:`~dungeondelve.delve.quests`); doing
it opens the stairs at the top (:mod:`~dungeondelve.delve.stairs`), and a ball
dropped down them takes the party a floor deeper, for :data:`FLOOR_POINTS`
times the floor left. Everything scores times the floor, and the floor carries
over from ball to ball. Named combos (:mod:`~dungeondelve.delve.combos`) score a
bonus and show their name a moment (:attr:`Delve.shown`).

The delver's level only helps (:mod:`~dungeondelve.delve.aid`): a ball saver
after each launch, easier quests, a fourth ball.
"""

from __future__ import annotations

from arcadekit.collide import Solid
from arcadekit.core import STEPS_A_SECOND
from arcadekit.vector import Vec

from dungeondelve.delve import aid, combos, quests, stairs
from dungeondelve.table import TARGET_TOPS, Table

MONSTER_POINTS = 100
SPIKE_POINTS = 10
RUNE_POINTS = 500
RELIT_POINTS = 50
WARD_POINTS = 2000  # all three runes lit
DOOR_POINTS = 25  # the closed stairs
FLOOR_POINTS = 1000  # going down, times the floor left
SHOWN_SECONDS = 1.5  # how long a combo's name or a note shows


class Delve(Table):
    """One delve, by a delver of ``level``."""

    def __init__(self, seed: int, level: int = 1) -> None:
        """Start on the first floor, with the help ``level`` gives."""
        super().__init__(seed, aid.balls(level))
        self.seed = seed
        self.level = level
        self.floor = 1
        self.descended = 0  # floors gone down
        self.quest = quests.pick(seed, 1, aid.ease(level))
        self.chain = combos.Chain()
        self.runes: set[int] = set()  # runes lit
        self.saver_until = 0  # the tick the ball saver lasts to
        self.down_until = 0  # the tick a ball down the stairs comes back out
        self.note = ""
        self.noted_at = 0
        self.told = False  # that this floor's stairs are open

    @property
    def open(self) -> bool:
        """Return whether the stairs down are open (the quest is done)."""
        return self.quest.done

    @property
    def saving(self) -> bool:
        """Return whether a ball that drains now would be given back."""
        return self.ticks < self.saver_until

    @property
    def down(self) -> bool:
        """Return whether the ball is down the stairs, the party going a floor deeper."""
        return self.ticks < self.down_until

    @property
    def shown(self) -> str:
        """Return the combo or note to show now (a moment after it happened), or ``""``."""
        if self.note and (self.ticks - self.noted_at) < SHOWN_SECONDS * STEPS_A_SECOND:
            return self.note
        return ""

    def say(self, note: str) -> None:
        """Show ``note`` on the table a moment."""
        self.note = note
        self.noted_at = self.ticks

    # ----- the table's hooks -----

    def hit(self, tag: str, normal: Vec) -> None:
        """Score a monster, a spiked wall that fired, a rune, or the closed door."""
        if tag.startswith("bumper"):
            index = int(tag.removeprefix("bumper"))
            self.bump(index, normal)
            if not self.on_tilt:
                self.quest.struck(index)
            self._add(MONSTER_POINTS)
            self._shot(combos.monster(index))
        elif tag == "sling" and self.sling_fired(normal):
            self._add(SPIKE_POINTS)
            self._shot(combos.WALL)
        elif tag.startswith("target"):
            self._rune(int(tag.removeprefix("target")))
        elif tag == stairs.DOOR.tag:
            self._add(DOOR_POINTS)
        self._opened()

    def extra_solids(self) -> tuple[Solid, ...]:
        """Return the door while the stairs are closed."""
        return () if self.open else (stairs.DOOR,)

    def holding(self) -> bool:
        """Hold the ball down the stairs, then kick it back out."""
        if self.down_until == 0:
            return False
        if self.down:
            return True
        self.down_until = 0
        self.ball.position, self.ball.velocity = stairs.kick_out(self.random)
        return False

    def drained(self) -> bool:
        """Give the ball back while the saver lasts (not after a tilt), once a ball."""
        if self.saving and not self.on_tilt:
            self.saver_until = 0
            self.say("Saved!")
            return True
        return False

    def launched(self) -> None:
        """Start the ball saver the level gives."""
        self.saver_until = self.ticks + aid.saver_seconds(self.level) * STEPS_A_SECOND

    def update(self) -> None:
        """Play a step, and take the ball down the stairs if it drops in."""
        super().update()
        if self.over or self.serving or self.down_until or not self.open:
            return
        if stairs.over(self.ball.position):
            self._descend()

    # ----- the rules -----

    def _rune(self, index: int) -> None:
        if index in self.runes:
            self._add(RELIT_POINTS)
        else:
            self.runes.add(index)
            self._add(RUNE_POINTS)
            if len(self.runes) == len(TARGET_TOPS):
                self.runes = set()
                self._add(WARD_POINTS)
                if not self.on_tilt:
                    self.quest.banked()
        self._shot(combos.rune(index))

    def _descend(self) -> None:
        self.ball.position, self.ball.velocity = stairs.CENTRE, Vec()
        self.down_until = self.ticks + round(stairs.HOLD_SECONDS * STEPS_A_SECOND)
        self.saver_until = 0
        self._add(FLOOR_POINTS)
        combo = self.chain.shot(combos.STAIRS, self.ticks)
        if combo == combos.DESCENT:
            self._add(2 * FLOOR_POINTS)
        self.floor += 1
        self.descended += 1
        self.quest = quests.pick(self.seed, self.floor, aid.ease(self.level))
        self.runes = set()
        self.told = False
        self.say(f"{combo}! Floor {self.floor}" if combo else f"Floor {self.floor}")

    def _shot(self, shot: str) -> None:
        if self.on_tilt:
            return
        combo = self.chain.shot(shot, self.ticks)
        if combo:
            self.quest.made(combo)
            self._add(combos.BONUS[combo])
            self.say(combo)

    def _opened(self) -> None:
        if self.open and not self.told:
            self.told = True
            said_now = self.note and self.noted_at == self.ticks
            self.say(f"{self.note} · The stairs open" if said_now else "The stairs open")

    def _add(self, points: int) -> None:
        if not self.on_tilt:
            self.score += points * self.floor
