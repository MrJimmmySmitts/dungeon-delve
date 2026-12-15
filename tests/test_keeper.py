"""Tests for the keeper: a finished game noted, the words, and what the screens are given."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from arcadeshell.records import record_text
from records_help import bests, book, top

from dungeondelve.classic import Pinball
from dungeondelve.delve.aid import FOURTH_BALL_AT
from dungeondelve.delve.game import Delve
from dungeondelve.delver import Delver
from dungeondelve.keeper import Keeper
from dungeondelve.ledger import note
from dungeondelve.modes import CLASSIC, DELVE, MODES, make
from dungeondelve.palette import DARK
from dungeondelve.progress import STEP, TOP, Progress, level_for, xp_earned, xp_for
from dungeondelve.save import NAME, Save, read
from dungeondelve.spec import SPEC
from dungeondelve.words import delver_text, finished_text, record_lines


def delved(score: int, floor: int = 1) -> Delve:
    """Return a delve over: ``score``, down to ``floor``."""
    game = Delve(1)
    game.start()
    game.score, game.floor, game.descended = score, floor, floor - 1
    game.end()
    return game


def classic(score: int) -> Pinball:
    """Return a classic game over, with ``score``."""
    game = Pinball(1)
    game.start()
    game.score = score
    game.end()
    return game


class ModesTests(unittest.TestCase):
    def test_delve_first_and_the_classic_beside_it(self) -> None:
        self.assertEqual(MODES, ((DELVE, "Delve"), (CLASSIC, "Classic")))
        self.assertIsInstance(make(1, CLASSIC, Delver(5)), Pinball)
        made = make(1, DELVE, Delver(FOURTH_BALL_AT))
        assert isinstance(made, Delve)
        self.assertEqual((made.level, made.balls), (FOURTH_BALL_AT, 4))
        self.assertIsInstance(make(1, "anything else"), Delve)


class ProgressTests(unittest.TestCase):
    def test_floors_earn_experience_and_the_classic_none(self) -> None:
        self.assertEqual(xp_earned(delved(500, floor=4)), 3)
        self.assertEqual(xp_earned(classic(400)), 0)

    def test_levels_come_from_experience_up_to_the_fourth_ball(self) -> None:
        self.assertEqual(TOP, FOURTH_BALL_AT)
        self.assertEqual([xp_for(n) for n in (0, 1, 2, 3)], [0, 0, STEP, 3 * STEP])
        self.assertEqual(level_for(STEP - 1), 1)
        self.assertEqual(level_for(STEP), 2)
        self.assertEqual(level_for(10**9), TOP)
        self.assertEqual(Progress(xp_for(TOP)).into, (0, 0))


class LedgerTests(unittest.TestCase):
    def test_a_delve_notes_its_score_and_its_floor(self) -> None:
        save = Save()
        done = note(save, delved(1200, floor=5))
        self.assertTrue(done.new_best, "a first delve")
        self.assertEqual((done.xp, save.xp, save.floors), (4, 4, 4))
        self.assertEqual((bests(save), save.played), ({DELVE: 1200}, {DELVE: 1}))
        self.assertEqual(save.deepest, 5)
        shallower = note(save, delved(300, floor=2))
        self.assertFalse(shallower.new_best)
        self.assertEqual(shallower.best_before, 1200)
        self.assertEqual((bests(save)[DELVE], save.deepest), (1200, 5), "the best are kept")

    def test_a_classic_game_has_its_own_best_and_teaches_nothing(self) -> None:
        save = Save()
        done = note(save, classic(2500))
        self.assertEqual((done.mode, done.floor, done.xp, save.xp), (CLASSIC, 0, 0, 0))
        self.assertEqual(bests(save), {CLASSIC: 2500})


class WordsTests(unittest.TestCase):
    def test_what_a_finished_game_says(self) -> None:
        save = Save(xp=STEP - 2)
        first = finished_text(note(save, delved(8000, floor=3)))
        self.assertEqual(
            first,
            "The party reached floor 3: 8,000 points, your best yet! +2 XP. You reached level 2!",
        )
        later = finished_text(note(save, delved(100)))
        self.assertEqual(later, "The party reached floor 1: 100 points. Your best is 8,000.")
        self.assertEqual(finished_text(note(save, classic(70))), "70 points, your best yet!")

    def test_the_delver_and_the_records(self) -> None:
        self.assertEqual(delver_text(Progress(STEP + 1)), f"Delver 2 · 1/{2 * STEP} XP")
        self.assertIn("as seasoned", delver_text(Progress(xp_for(TOP))))
        save = Save(
            records=book({DELVE: 1500}), played={DELVE: 4, CLASSIC: 1}, deepest=7, floors=12
        )
        self.assertEqual(
            record_lines(save),
            (
                "Delve: best 1,500, 4 delves",
                "Classic: best 0, 1 games",
                "Deepest floor reached: 7",
                "Floors gone down: 12",
            ),
        )


class KeeperTests(unittest.TestCase):
    def setUp(self) -> None:
        self._dir = tempfile.TemporaryDirectory()
        self.addCleanup(self._dir.cleanup)
        self.path = Path(self._dir.name) / NAME
        self.told: list[str] = []
        self.changes = 0

        def changed() -> None:
            self.changes += 1

        self.keeper = Keeper(self.path, DARK, self.told.append, changed)

    def test_it_gives_the_screens_the_delver_the_mode_and_the_best(self) -> None:
        self.assertEqual(self.keeper.player(SPEC), Delver(1))
        self.assertEqual(self.keeper.variant(SPEC), DELVE)
        records = self.keeper.records(SPEC, DELVE)
        self.assertEqual(record_text(records, 0), "0")
        self.assertIs(self.keeper.colours, DARK)
        self.assertIsNone(self.keeper.prize_earned(SPEC), "no prizes on its own")

    def test_a_mode_picked_is_remembered_and_a_strange_one_is_not(self) -> None:
        self.keeper.remember_variant(SPEC, CLASSIC)
        self.assertEqual(read(self.path).mode, CLASSIC)
        self.keeper.remember_variant(SPEC, "tetris")
        self.assertEqual(read(self.path).mode, CLASSIC)

    def test_a_finished_game_is_written_at_once_and_said(self) -> None:
        self.keeper.save.xp = STEP - 1
        said = self.keeper.finished(SPEC, delved(600, floor=2), DELVE)
        self.assertIn("your best yet!", said)
        self.assertIn("level 2", said)
        self.assertEqual(self.changes, 1)
        self.assertEqual(bests(read(self.path)), {DELVE: 600})
        self.assertEqual(self.keeper.player(SPEC).level, 2)
        self.assertEqual(top(self.keeper.records(SPEC, DELVE)), 600)
        self.keeper.say("hello")
        self.assertEqual(self.told, ["hello"])

    def test_a_game_of_another_kind_is_not_noted(self) -> None:
        self.assertEqual(self.keeper.finished(SPEC, object(), DELVE), "")  # type: ignore[arg-type]
        self.assertEqual(self.changes, 0)

    def test_a_damaged_save_is_said_and_set_aside(self) -> None:
        self.path.write_text("{oops", encoding="utf-8")
        Keeper(self.path, DARK, self.told.append)
        self.assertIn("damaged", self.told[-1])


if __name__ == "__main__":
    unittest.main()
