"""Tests for the game on screen: the dungeon and the classic drawn, and the spec."""

from __future__ import annotations

import unittest

from arcadekit.core import Control
from arcadekit.deeds import Deed
from arcadekit.vector import Vec
from sketches import Recorder
from sketchkit.palette import Palette, mix

from dungeondelve.classic import Pinball
from dungeondelve.delve.combos import MONSTER
from dungeondelve.delve.game import Delve
from dungeondelve.delve.places import CRYPT, HALL
from dungeondelve.delve.quests import slay
from dungeondelve.drawing import draw
from dungeondelve.modes import MODES, make
from dungeondelve.palette import DARK, LIGHT
from dungeondelve.spec import SPEC
from dungeondelve.table import TABLE


def drawn(game: Pinball | Delve, colours: Palette = LIGHT) -> Recorder:
    sketch = Recorder(colours)
    draw(sketch, game)  # type: ignore[arg-type]
    return sketch


def circles(sketch: Recorder, at: Vec) -> list[object]:
    """Return what the circles at ``at`` are filled with."""
    pairs = zip(sketch.named("circle"), sketch.how("circle"), strict=True)
    return [how["fill"] for args, how in pairs if (args[0].x, args[0].y) == (at.x, at.y)]


class DelveDrawingTests(unittest.TestCase):
    def test_a_monster_has_two_eyes_and_lights_when_struck(self) -> None:
        game = Delve(1)
        sketch = drawn(game)
        eyes = [args for args in sketch.named("circle") if args[1] == 0.22]
        self.assertEqual(len(eyes), 2 * len(TABLE.bumpers))
        at = TABLE.bumpers[1].centre
        self.assertEqual(circles(sketch, at), [mix(LIGHT.red, LIGHT.surface, 0.6)])
        game.start()
        game.serving = False
        game.ball.position, game.ball.velocity = at + Vec(0, 1.75), Vec(0, -0.1)
        game.step()
        self.assertEqual(circles(drawn(game), at), [LIGHT.red])

    def test_a_rune_glows_once_its_lit(self) -> None:
        game = Delve(1)
        game.lights[0].hit(1)
        runes = [how["fill"] for how in drawn(game).how("box") if how["line"] == LIGHT.purple]
        self.assertEqual(runes, [None, LIGHT.purple, None])

    def test_the_spiked_walls_have_teeth(self) -> None:
        lines = [how for how in drawn(Delve(1)).how("line") if how["colour"] == LIGHT.red]
        teeth = [how for how in lines if how["width"] == 0.1]
        self.assertEqual((len(teeth), len(lines) - len(teeth)), (8, 2))

    def test_the_door_is_barred_then_opens_into_a_dark_hole(self) -> None:
        for colours, dark in ((LIGHT, LIGHT.text), (DARK, DARK.shadow)):
            game = Delve(1)
            shut = drawn(game, colours)
            self.assertEqual(circles(shut, HALL.stairs.centre), [colours.raised])
            game.quest = slay(1)
            game.quest.did(Deed(MONSTER, 0))
            down = drawn(game, colours)
            self.assertEqual(circles(down, HALL.stairs.centre), [dark])
            self.assertIn("The stairs are open", down.words())
            for sketch, colour in ((shut, colours.amber), (down, colours.primary)):
                bars = [how for how in sketch.how("line")
                        if how["width"] == 0.08 and how["colour"] == colour]  # fmt: skip
                self.assertEqual(len(bars), 3)

    def test_the_crypt_is_drawn_as_it_lies(self) -> None:
        game = Delve(1)
        game.times, game.place, game.quest = 3, CRYPT, slay(8)
        game.go_to(CRYPT.table, CRYPT.stairs)
        sketch = drawn(game)
        self.assertEqual(sketch.words(), ["Floor 3 · The crypt", "Slay 8 monsters · 0/8"])
        eyes = [args for args in sketch.named("circle") if args[1] == 0.22]
        self.assertEqual(len(eyes), 8)
        self.assertEqual(circles(sketch, CRYPT.stairs.centre), [LIGHT.raised])
        bars = [args[0].y for args, how in zip(sketch.named("line"), sketch.how("line"),
                                               strict=True)
                if how["width"] == 0.08 and how["colour"] == LIGHT.amber]  # fmt: skip
        self.assertEqual(bars, [CRYPT.stairs.centre.y - 0.75] * 3, "over these stairs")
        teeth = [how for how in sketch.how("line")
                 if how["colour"] == LIGHT.red and how["width"] == 0.1]  # fmt: skip
        self.assertEqual(len(teeth), 12)

    def test_the_floor_and_how_far_the_quest_has_got(self) -> None:
        game = Delve(1)
        game.times, game.quest = 4, slay(8)
        game.quest.did(Deed(MONSTER, 0))
        self.assertEqual(drawn(game).words(), ["Floor 4", "Slay 8 monsters · 1/8"])

    def test_a_light_shows_while_the_balls_saved(self) -> None:
        game = Delve(1, level=3)
        self.assertNotIn(LIGHT.green, [how.get("fill") for how in drawn(game).how("circle")])
        game.launched()
        self.assertIn(LIGHT.green, [how.get("fill") for how in drawn(game).how("circle")])
        game.end()
        self.assertNotIn(LIGHT.green, [how.get("fill") for how in drawn(game).how("circle")])

    def test_the_worst_news_shows_by_itself(self) -> None:
        game = Delve(1)
        game.say("Smite")
        self.assertIn("Smite", drawn(game).words())
        game.nudged.danger = 2.0
        self.assertIn("Careful!", drawn(game).words())
        self.assertNotIn("Smite", drawn(game).words())
        game.nudged.tilted = True
        self.assertIn("TILT", drawn(game).words())


class ClassicDrawingTests(unittest.TestCase):
    def test_the_multiplier_shows_past_the_first_unless_its_tilted(self) -> None:
        game = Pinball(1)
        self.assertEqual(drawn(game).words(), [])
        game.times = 3
        self.assertEqual(drawn(game, DARK).words(), ["3×"])
        game.nudged.danger = 2.0
        self.assertEqual(drawn(game).words(), ["Careful!"])
        game.nudged.tilted = True
        self.assertEqual(drawn(game).words(), ["TILT"])

    def test_its_the_plain_table(self) -> None:
        sketch = drawn(Pinball(1))
        self.assertNotIn(LIGHT.red, [how["colour"] for how in sketch.how("line")])
        self.assertEqual(len([args for args in sketch.named("circle") if args[1] == 0.22]), 0)


class SpecTests(unittest.TestCase):
    def test_the_spec_offers_both_modes_and_the_table_controls(self) -> None:
        self.assertEqual((SPEC.key, SPEC.name, SPEC.icon), ("dungeondelve", "Dungeon Delve", "⚔️"))
        self.assertEqual(SPEC.variants, MODES)
        self.assertIs(SPEC.make, make)
        self.assertIs(SPEC.draw, draw)
        self.assertEqual(SPEC.keys["Slash"], Control.RIGHT)
        self.assertTrue(SPEC.halves)
        self.assertEqual([button.label for button in SPEC.buttons], ["Launch", "Nudge"])
        self.assertEqual(SPEC.banner_at, 18.5)


if __name__ == "__main__":
    unittest.main()
