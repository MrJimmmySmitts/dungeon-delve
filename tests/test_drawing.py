"""Tests for the game on screen: the dungeon and the classic drawn, and the spec."""

from __future__ import annotations

import unittest
from typing import Any

from arcadekit.core import Control
from arcadekit.vector import Vec

from dungeondelve.classic import Pinball
from dungeondelve.delve import stairs
from dungeondelve.delve.game import Delve
from dungeondelve.delve.quests import Kind, Quest
from dungeondelve.drawing.game import draw_game
from dungeondelve.drawing.table import waiting
from dungeondelve.modes import MODES, make
from dungeondelve.palette import DARK, LIGHT
from dungeondelve.spec import KEYS, SPEC
from dungeondelve.table import BUMPERS, HEIGHT, TARGET_TOPS, WIDTH


class Recorder:
    """A sketch that notes what it's asked to draw."""

    def __init__(self, colours: Any = LIGHT) -> None:
        self.colours = colours
        self.marks: list[tuple[str, tuple[Any, ...], dict[str, Any]]] = []

    def __getattr__(self, name: str) -> Any:
        def mark(*args: Any, **kwargs: Any) -> float:
            self.marks.append((name, args, kwargs))
            return 10.0

        return mark

    def named(self, name: str) -> list[tuple[Any, ...]]:
        return [args for kind, args, _ in self.marks if kind == name]

    def words(self) -> list[str]:
        return [args[2] for args in self.named("text")]

    def fills(self) -> set[str]:
        return {kwargs["fill"] for _, _, kwargs in self.marks if kwargs.get("fill")}


def drawn(game: Pinball | Delve, colours: Any = LIGHT) -> Recorder:
    sketch = Recorder(colours)
    draw_game(sketch, game)  # type: ignore[arg-type]
    return sketch


class DelveDrawingTests(unittest.TestCase):
    def test_the_dungeon_draws_in_both_themes(self) -> None:
        for colours in (LIGHT, DARK):
            sketch = drawn(Delve(1), colours)
            self.assertEqual(sketch.named("frame"), [(0, 0, WIDTH, HEIGHT)])
            words = sketch.words()
            self.assertIn("Floor 1", words)
            quest = Delve(1).quest
            self.assertIn(f"{quest.text} · 0/{quest.need}", words)
            eyes = [args for args in sketch.named("circle") if args[1] < 0.5]
            self.assertGreaterEqual(len(eyes), 2 * len(BUMPERS), "two eyes on each monster")

    def test_what_is_lit_shows(self) -> None:
        game = Delve(1)
        game.runes = {0}
        game.bumped[1] = game.ticks
        sketch = drawn(game)
        self.assertIn(LIGHT.purple, sketch.fills(), "a lit rune")
        self.assertIn(LIGHT.red, sketch.fills(), "a struck monster")
        dark = drawn(Delve(1))
        self.assertNotIn(LIGHT.purple, dark.fills())

    def test_the_stairs_open_into_a_hole(self) -> None:
        game = Delve(1)
        door = drawn(game)
        self.assertIn(LIGHT.raised, door.fills())
        game.quest = Quest(Kind.SLAY, 1)
        game.quest.struck(0)
        hole = drawn(game)
        self.assertNotIn(LIGHT.raised, hole.fills(), "no door")
        self.assertIn(LIGHT.text, hole.fills(), "a dark hole in the light theme")
        self.assertIn(DARK.shadow, drawn(game, DARK).fills(), "and in the dark")
        self.assertIn("The stairs are open", hole.words())

    def test_notes_the_saver_and_a_ball_down_the_stairs(self) -> None:
        game = Delve(1, level=3)
        game.say("Ambush")
        game.launched()
        sketch = drawn(game)
        self.assertIn("Ambush", sketch.words())
        self.assertIn(LIGHT.green, sketch.fills(), "the ball saver")
        game.down_until = game.ticks + 10
        balls = [args for args in drawn(game).named("circle") if args[0] == game.ball.position]
        self.assertEqual(balls, [], "no ball while it's down the stairs")

    def test_a_tilt_and_a_warning_show_over_the_notes(self) -> None:
        game = Delve(1)
        game.say("Smite")
        game.danger = 2.0
        self.assertIn("Careful!", drawn(game).words())
        self.assertNotIn("Smite", drawn(game).words())
        game.on_tilt = True
        self.assertIn("TILT", drawn(game).words())


class ClassicDrawingTests(unittest.TestCase):
    def test_the_old_table_draws_with_its_multiplier(self) -> None:
        game = Pinball(1)
        game.lit = {2}
        game.multiplier = 3
        sketch = drawn(game, DARK)
        self.assertIn("3×", sketch.words())
        self.assertIn(DARK.amber, sketch.fills(), "a lit target")
        self.assertEqual(len([a for a in sketch.named("box") if a[0] == 0.0]), len(TARGET_TOPS))
        game.on_tilt = True
        self.assertIn("TILT", drawn(game).words())

    def test_spare_balls_and_none_once_over(self) -> None:
        game = Pinball(1)
        spare = [args for args in drawn(game).named("circle") if args[0].y > 34]
        self.assertEqual(len(spare), game.balls - 1)
        game.start()
        game.end()
        balls = [args for args in drawn(game).named("circle") if args[0] == game.ball.position]
        self.assertEqual(balls, [])


class SpecTests(unittest.TestCase):
    def test_the_spec_offers_both_modes_and_the_table_controls(self) -> None:
        self.assertEqual((SPEC.key, SPEC.name, SPEC.icon), ("dungeondelve", "Dungeon Delve", "⚔️"))
        self.assertEqual(SPEC.variants, MODES)
        self.assertIs(SPEC.make, make)
        self.assertEqual(KEYS["Z"], Control.LEFT)
        self.assertEqual(KEYS["Slash"], Control.RIGHT)
        self.assertTrue(SPEC.halves)
        self.assertEqual([button.label for button in SPEC.buttons], ["Launch", "Nudge"])

    def test_waiting_means_a_ball_on_the_plunger_not_yet_pulled(self) -> None:
        game = Delve(1)
        self.assertTrue(waiting(game))
        game.press(Control.ACTION)
        game.step()
        self.assertFalse(waiting(game))
        self.assertLess(stairs.CENTRE.y, BUMPERS[0].y, "the stairs are above the monsters")
        self.assertEqual(stairs.over(stairs.CENTRE + Vec(0.5, 0)), True)


if __name__ == "__main__":
    unittest.main()
