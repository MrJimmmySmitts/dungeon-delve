"""Tests for what another app takes (Number Go Up): the game, never the standalone app."""

from __future__ import annotations

import subprocess
import sys
import unittest

STANDALONE = ("dungeondelve.app", "dungeondelve.progress", "alloengine.keeper",
              "dungeondelve.desktop", "dungeondelve.phone", "dungeondelve.__main__", "PySide6",
              "flet")  # fmt: skip


class EmbedTests(unittest.TestCase):
    def test_the_embedded_game_brings_in_no_toolkit_and_none_of_the_standalone_app(
        self,
    ) -> None:
        script = "import sys; import dungeondelve.embed; print(' '.join(sorted(sys.modules)))"
        run = subprocess.run(
            [sys.executable, "-c", script], capture_output=True, text=True, check=True
        )
        loaded = set(run.stdout.split())
        pulled = sorted(name for name in loaded if name.startswith(STANDALONE))
        self.assertEqual(pulled, [])
        self.assertIn("dungeondelve.delve.game", loaded)

    def test_it_names_what_it_holds(self) -> None:
        from dungeondelve import embed

        for name in embed.__all__:
            self.assertTrue(hasattr(embed, name), name)
        self.assertEqual(embed.SPEC.name, "Dungeon Delve")
        self.assertEqual([key for key, _ in embed.MODES], [embed.DELVE, embed.CLASSIC])
        self.assertEqual(embed.make(1, embed.DELVE, embed.Delver(8)).balls, 4)
        self.assertIsInstance(embed.make(1, embed.DELVE), embed.Delve)
        self.assertIsInstance(embed.make(1, embed.CLASSIC), embed.Pinball)


if __name__ == "__main__":
    unittest.main()
