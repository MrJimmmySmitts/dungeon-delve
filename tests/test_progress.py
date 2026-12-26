"""What's kept between games: the level, the floors and records; a hostile save refused."""

from __future__ import annotations

import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from alloengine.keeper import Keeper

from dungeondelve.app import APP
from dungeondelve.classic import Pinball
from dungeondelve.delve.game import Delve
from dungeondelve.delver import Delver
from dungeondelve.modes import CLASSIC, DELVE, MODES, make
from dungeondelve.palette import DARK
from dungeondelve.spec import SPEC


def entry(score: int) -> dict[str, object]:
    return {"score": score, "seconds": 61.5, "won": False, "at": "2026-12-20T10:00:00+00:00"}


OLD = {
    "version": 1,
    "xp": 13,
    "mode": "classic",
    "records": {"delve": {"ranking": "highest", "entries": [entry(12000), entry(770)]}},
    "played": {"delve": 9, "classic": 1},
    "deepest": 6,
    "floors": 13,
}
"""A save as version 0.4.0 wrote it."""

OLDER = {"version": 1, "xp": 2, "mode": "delve", "best": {"delve": 3400}, "played": {"delve": 2}}
"""One from before the top 10s."""


def delved(score: int, floor: int = 1) -> Delve:
    """Return a delve over: ``score``, down to ``floor``."""
    game = Delve(1)
    game.start()
    game.score, game.times = score, floor
    game.end()
    return game


def classic(score: int, times: int = 1) -> Pinball:
    """Return a classic game over, with ``score``."""
    game = Pinball(1)
    game.start()
    game.score, game.times = score, times
    game.end()
    return game


class ModesTests(unittest.TestCase):
    def test_delve_first_and_the_classic_beside_it(self) -> None:
        self.assertEqual(MODES, ((DELVE, "Delve"), (CLASSIC, "Classic")))
        self.assertIsInstance(make(1, CLASSIC, Delver(5)), Pinball)
        made = make(1, DELVE, Delver(8))
        assert isinstance(made, Delve)
        self.assertEqual((made.level, made.balls), (8, 4))
        self.assertIsInstance(make(1, "anything else"), Delve)


class KeeperTests(unittest.TestCase):
    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "save.json"
        self.said: list[str] = []

    def keeper(self) -> Keeper:
        return APP.make_host(self.path, DARK, self.said.append, lambda: None)

    def write(self, save: object) -> None:
        self.path.write_text(json.dumps(save), "utf-8")

    def test_a_new_delver(self) -> None:
        keeper = self.keeper()
        self.assertEqual(keeper.level_text(), "Delver 1 · 0/2 XP")
        self.assertEqual((keeper.variant(SPEC), keeper.player(SPEC)), (DELVE, Delver(1)))
        self.assertEqual(self.said, [])

    def test_a_delve_is_noted_and_its_floors_teach(self) -> None:
        said = self.keeper().finished(SPEC, delved(8000, floor=4), DELVE)
        self.assertEqual(
            said,
            "The party reached floor 4: 8,000 points, your best yet! +3 XP. You reached level 2!",
        )
        keeper = self.keeper()
        self.assertEqual(keeper.level_text(), "Delver 2 · 1/4 XP", "written at once")
        self.assertEqual(keeper.player(SPEC), Delver(2))
        said = keeper.finished(SPEC, delved(100), DELVE)
        self.assertEqual(said, "The party reached floor 1: 100 points. Your best is 8,000.")
        keeper.finished(SPEC, delved(200, floor=3), DELVE)
        self.assertEqual(list(keeper.lines()), [
            "Delve: best 8,000, 3 delves", "Classic: best 0, 0 games",
            "Deepest floor reached: 4", "Floors gone down: 5",
        ])  # fmt: skip

    def test_the_same_again_is_no_new_best(self) -> None:
        self.keeper().finished(SPEC, classic(50), CLASSIC)
        said = self.keeper().finished(SPEC, classic(50), CLASSIC)
        self.assertEqual(said, "50 points. Your best is 50.")

    def test_the_classic_teaches_nothing(self) -> None:
        said = self.keeper().finished(SPEC, classic(70, times=4), CLASSIC)
        self.assertEqual(said, "70 points, your best yet!")
        self.assertEqual(self.keeper().level_text(), "Delver 1 · 0/2 XP")
        self.assertIn("Deepest floor reached: 0", self.keeper().lines())

    def test_levels_come_from_experience_up_to_the_fourth_ball(self) -> None:
        for xp, says in ((1, "Delver 1 · 1/2 XP"), (2, "Delver 2 · 0/4 XP"),
                         (55, "Delver 7 · 13/14 XP"),
                         (56, "Delver 8 · as seasoned as a delver gets"),
                         (10**9, "Delver 8 · as seasoned as a delver gets")):  # fmt: skip
            self.write({"version": 1, "xp": xp})
            self.assertEqual(self.keeper().level_text(), says)

    def test_the_mode_picked_is_remembered_and_a_strange_one_isnt(self) -> None:
        self.keeper().remember_variant(SPEC, CLASSIC)
        self.keeper().remember_variant(SPEC, "tetris")
        self.assertEqual(self.keeper().variant(SPEC), CLASSIC)

    def test_a_save_from_before_still_opens_and_is_kept_as_it_was(self) -> None:
        self.write(OLD)
        keeper = self.keeper()
        self.assertEqual(self.said, [])
        self.assertEqual(keeper.level_text(), "Delver 4 · 1/8 XP")
        self.assertEqual(keeper.variant(SPEC), CLASSIC)
        self.assertEqual([e.score for e in keeper.records(SPEC, DELVE).entries], [12000, 770])
        self.assertIn("Deepest floor reached: 6", keeper.lines())
        self.assertEqual(keeper.save.to_dict(), OLD)

    def test_a_best_from_before_the_records_is_the_first_of_them(self) -> None:
        self.write(OLDER)
        self.assertIn("Delve: best 3,400, 2 delves", self.keeper().lines())
        self.assertEqual(self.said, [])

    def test_a_hostile_save_is_put_aside_and_the_party_starts_afresh(self) -> None:
        hostile: tuple[object, ...] = (
            [], "save", {"version": 2}, {"version": 1, "xp": -1}, {"version": 1, "xp": 10**13},
            {"version": 1, "xp": True}, {"version": 1, "mode": "'; DROP TABLE saves; --"},
            {"version": 1, "played": {"tetris": 3}}, {"version": 1, "deepest": "down"},
            {"version": 1, "floors": -4}, {"version": 1, "best": {"tetris": 1}},
            {"version": 1, "records": {"tetris": []}}, {"version": 1, "records": "fast"},
            {"version": 1, "pad": "x" * 2_000_000},
        )  # fmt: skip
        for bad in hostile:
            with self.subTest(bad=str(bad)[:50]):
                self.said.clear()
                self.write(bad)
                self.assertEqual(self.keeper().level_text(), "Delver 1 · 0/2 XP")
                self.assertTrue(self.said, "it says so")
                self.assertIn("damaged", self.said[0])
                self.assertTrue(self.said[0].endswith("so the party starts afresh."))
                self.assertTrue(self.path.with_name("save.json.damaged").exists())

    def test_where_it_is_kept(self) -> None:
        with mock.patch.dict(os.environ, {"DUNGEONDELVE_HOME": "elsewhere"}):
            self.assertEqual(APP.save_path(), Path("elsewhere") / "save.json")
        with mock.patch.dict(os.environ, {"DUNGEONDELVE_HOME": ""}):
            self.assertIn(APP.save_path().parent.name, ("DungeonDelve", "dungeondelve"))


if __name__ == "__main__":
    unittest.main()
