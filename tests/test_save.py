"""Tests for the save: what's kept, where, and refusing a damaged or hostile one."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from records_help import bests, book
from savekit.check import DamagedError

from dungeondelve.save import (
    MOST_BYTES,
    MOST_NUMBER,
    NAME,
    RANKING,
    VERSION,
    Save,
    load,
    read,
    save_dir,
    store,
)


class SaveTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self._dir = tempfile.TemporaryDirectory()
        self.addCleanup(self._dir.cleanup)
        self.path = Path(self._dir.name) / "dungeondelve" / NAME

    def write(self, data: object) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(data), encoding="utf-8")


class SaveTests(SaveTestCase):
    def test_no_save_is_a_new_one(self) -> None:
        self.assertEqual(read(self.path), Save())
        self.assertEqual(load(self.path), (Save(), ""))

    def test_a_save_comes_back_as_it_was_kept(self) -> None:
        save = Save(42, "classic", book({"delve": 412, "classic": 30}), {"delve": 5}, 6, 9)
        store(self.path, save)
        self.assertEqual(read(self.path), save)
        self.assertFalse(self.path.with_name(NAME + ".partial").exists(), "written whole")
        kept = json.loads(self.path.read_text(encoding="utf-8"))
        self.assertEqual(kept["version"], VERSION)
        self.assertEqual(bests(read(self.path)), {"delve": 412, "classic": 30})
        self.assertNotIn("best", kept, "the records instead")
        self.assertEqual(kept["records"]["delve"]["ranking"], "highest")
        self.assertEqual((kept["deepest"], kept["floors"]), (6, 9))

    def test_a_save_from_before_the_records_keeps_its_best_scores(self) -> None:
        self.write({"version": VERSION, "best": {"delve": 77}})
        board = read(self.path).records.board("delve", RANKING)
        self.assertEqual([(e.score, e.at) for e in board.entries], [(77, None)])

    def test_an_older_save_without_some_tables_still_reads(self) -> None:
        self.write({"version": VERSION, "xp": 5})
        self.assertEqual(read(self.path), Save(xp=5))


class HostileSaveTests(SaveTestCase):
    def test_damaged_or_hostile_saves_are_refused(self) -> None:
        good = {"version": VERSION, "xp": 1, "mode": "delve", "best": {}, "deepest": 2}
        hostile: dict[str, object] = {
            "not a table": [1, 2, 3],
            "another version": {**good, "version": 99},
            "no such mode": {**good, "mode": "levels'; DROP TABLE x;--"},
            "negative": {**good, "xp": -1},
            "huge": {**good, "xp": MOST_NUMBER + 1},
            "a fraction": {**good, "xp": 1.5},
            "a flag": {**good, "xp": True},
            "a string": {**good, "xp": "100"},
            "unknown mode's best": {**good, "best": {"tetris": 1}},
            "a negative best": {**good, "best": {"delve": -1}},
            "best not a table": {**good, "best": [1]},
            "records not a table": {**good, "records": [1]},
            "records of no such mode": {**good, "records": {"tetris": {"ranking": "highest"}}},
            "a record's score a word": {
                **good,
                "records": {"classic": {"ranking": "highest", "entries": [{"score": "x"}]}},
            },
            "a negative floor": {**good, "deepest": -3},
            "huge floors": {**good, "floors": MOST_NUMBER + 1},
            "a long table": {**good, "played": {str(n): 1 for n in range(100)}},
        }
        for what, data in hostile.items():
            with self.subTest(what):
                self.write(data)
                with self.assertRaises(DamagedError):
                    read(self.path)

    def test_not_json_too_big_or_not_text_is_refused(self) -> None:
        self.path.parent.mkdir(parents=True)
        for what, content in {
            "not JSON": b"{not json",
            "too big": b" " * (MOST_BYTES + 1),
            "not text": b"\xff\xfe\x00",
        }.items():
            with self.subTest(what):
                self.path.write_bytes(content)
                with self.assertRaises(DamagedError):
                    read(self.path)

    def test_a_damaged_save_is_put_aside_and_the_delver_starts_afresh(self) -> None:
        self.write({"version": VERSION, "xp": -5})
        save, problem = load(self.path)
        self.assertEqual(save, Save())
        self.assertIn("damaged", problem)
        aside = self.path.with_name(NAME + ".damaged")
        self.assertTrue(aside.exists(), "kept, not deleted")
        self.assertFalse(self.path.exists())


class SaveDirTests(unittest.TestCase):
    def test_where_it_is_kept(self) -> None:
        self.assertEqual(
            save_dir({"DUNGEONDELVE_HOME": "here", "APPDATA": "x"}, "win32"), Path("here")
        )
        self.assertEqual(
            save_dir({"FLET_APP_STORAGE_DATA": "/data/app"}, "linux"), Path("/data/app")
        )
        self.assertEqual(
            save_dir({"APPDATA": "C:/Users/a/AppData"}, "win32"),
            Path("C:/Users/a/AppData/DungeonDelve"),
        )
        self.assertEqual(
            save_dir({"XDG_DATA_HOME": "/home/a/data"}, "linux"),
            Path("/home/a/data/dungeondelve"),
        )
        self.assertEqual(save_dir({}, "linux"), Path.home() / ".local" / "share" / "dungeondelve")


if __name__ == "__main__":
    unittest.main()
