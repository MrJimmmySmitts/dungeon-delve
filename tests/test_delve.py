"""Tests for Delve: the floors, their quests, the combos, the stairs and what a level gives."""

from __future__ import annotations

import unittest

from arcadekit.core import STEP, STEPS_A_SECOND, Control, replay
from arcadekit.vector import Vec

from dungeondelve.delve import aid, combos, stairs
from dungeondelve.delve.combos import AMBUSH, CHARGE, COMBOS, DESCENT, SMITE, WARDING, Chain, Combo
from dungeondelve.delve.game import (
    DOOR_POINTS,
    FLOOR_POINTS,
    MONSTER_POINTS,
    RUNE_POINTS,
    WARD_POINTS,
    Delve,
)
from dungeondelve.delve.quests import SKILLS, SLAY_MOST, Lair, Runes, Skill, Slay, pick
from dungeondelve.table import BALL_RADIUS, BUMPER_RADIUS, BUMPERS, TARGET_TOPS

SECOND = STEPS_A_SECOND


def run(game: Delve, seconds: float) -> None:
    for _ in range(round(seconds * STEPS_A_SECOND)):
        game.step()


STILL = Vec()


def place(game: Delve, at: Vec, velocity: Vec = STILL) -> None:
    """Put the ball in play at ``at``, moving at ``velocity`` (units a second)."""
    game.start()
    game.serving = False
    game.ball.position = at
    game.ball.velocity = velocity * STEP


def strike(game: Delve, monster: int) -> None:
    """Send the ball into ``monster`` from below."""
    place(game, BUMPERS[monster] + Vec(0, BUMPER_RADIUS + BALL_RADIUS + 0.3), Vec(0, -20))
    run(game, 0.05)


def light(game: Delve, rune: int) -> None:
    """Send the ball into ``rune`` from the right."""
    place(game, Vec(2.0, TARGET_TOPS[rune] + 0.7), Vec(-20, 0))
    run(game, 0.15)


def open_stairs(game: Delve) -> None:
    game.quest = Slay(1)
    game.quest.struck(0)


def drop_in(game: Delve) -> None:
    """Roll the ball over the open stairs."""
    place(game, stairs.CENTRE + Vec(0, 0.3), Vec(0, -2))
    game.step()


class AidTests(unittest.TestCase):
    def test_the_level_helps_and_never_scores_more(self) -> None:
        self.assertEqual([aid.saver_seconds(n) for n in (1, 2, 3, 6, 9)], [0, 2, 4, 10, 10])
        self.assertEqual([aid.ease(n) for n in (1, 2, 3, 4, 5)], [0, 0, 1, 1, 2])
        self.assertEqual([aid.balls(n) for n in (1, 7, 8)], [3, 3, 4])


class QuestTests(unittest.TestCase):
    def test_a_floors_quest_is_the_same_for_the_same_seed(self) -> None:
        self.assertEqual(pick(4, 2), pick(4, 2))
        kinds = {type(pick(seed, 1)) for seed in range(40)}
        self.assertEqual(kinds, {Slay, Runes, Lair}, "no skill on floor 1")
        deeper = {type(pick(seed, 3)) for seed in range(60)}
        self.assertIn(Skill, deeper)

    def test_deeper_floors_ask_more(self) -> None:
        slay = {q.need for seed in range(80) if isinstance(q := pick(seed, 1), Slay)}
        self.assertEqual(slay, {8})
        deep = {q.need for seed in range(80) if isinstance(q := pick(seed, 30), Slay)}
        self.assertEqual(deep, {SLAY_MOST})
        runes = {q.need for seed in range(80) if isinstance(q := pick(seed, 7), Runes)}
        self.assertEqual(runes, {3})
        lair = {q.need for seed in range(80) if isinstance(q := pick(seed, 4), Lair)}
        self.assertEqual(lair, {3})

    def test_the_level_eases_them(self) -> None:
        for seed in range(40):
            hard, easy = pick(seed, 7), pick(seed, 7, ease=4)
            self.assertIs(type(hard), type(easy))
            if not isinstance(hard, Skill):
                self.assertLess(easy.need, hard.need)
            self.assertGreaterEqual(pick(seed, 1, ease=99).need, 1)

    def test_each_kind_counts_its_own(self) -> None:
        slay = Slay(3)
        for monster in (0, 0, 2):
            slay.struck(monster)
        self.assertTrue(slay.done)
        lair = Lair(2)
        for monster in (0, 0, 1, 1, 2):
            lair.struck(monster)
        self.assertEqual((lair.got, lair.done), (1, False), "the third needs another")
        runes = Runes(2)
        runes.banked()
        self.assertEqual(runes.got, 1)
        skill = Skill(1, SMITE)
        skill.made(AMBUSH)
        self.assertFalse(skill.done)
        skill.made(SMITE)
        self.assertTrue(skill.done)
        self.assertNotIn(DESCENT, SKILLS, "Descent needs the stairs open already")

    def test_a_new_kind_need_only_say_what_it_counts(self) -> None:
        class Tricks(Slay):
            def made(self, combo: Combo) -> None:
                self.strikes += 1

            def struck(self, monster: int) -> None:
                pass

        game = Delve(1)
        game.quest = Tricks(1)
        for _ in range(3):
            self.assertFalse(game.open)
            strike(game, 1)
        self.assertTrue(game.open, "a Smite")

    def test_it_says_what_it_asks(self) -> None:
        self.assertEqual(Slay(8).text, "Slay 8 monsters")
        self.assertEqual(Runes(1).text, "Light the runes")
        self.assertEqual(Runes(2).text, "Light the runes 2 times")
        self.assertEqual(Lair(1).text, "Clear the lair")
        self.assertEqual(Lair(3).text, "Clear the lair: 3 on each")
        self.assertEqual(Skill(1, WARDING).text, "Show your skill: Warding")


class ComboTests(unittest.TestCase):
    def shots(self, *shots: str, apart: int = SECOND) -> list[Combo | None]:
        chain = Chain()
        return [chain.shot(shot, (index + 1) * apart) for index, shot in enumerate(shots)]

    def test_each_named_combo(self) -> None:
        m, r = combos.monster, combos.rune
        self.assertEqual(self.shots(m(0), m(1), m(2))[-1], AMBUSH)
        self.assertEqual(self.shots(m(1), m(1), m(1))[-1], SMITE)
        self.assertEqual(self.shots(r(2), r(0), r(1))[-1], WARDING)
        self.assertEqual(self.shots(combos.WALL, m(0), apart=SECOND // 2)[-1], CHARGE)
        self.assertEqual(self.shots(r(0), combos.STAIRS)[-1], DESCENT)
        self.assertEqual(self.shots(m(0), m(0), m(1)), [None] * 3)
        self.assertEqual(self.shots(r(0), r(0), r(1)), [None] * 3)

    def test_each_ones_name_and_bonus(self) -> None:
        said = [(combo.name, combo.bonus) for combo in COMBOS]
        self.assertEqual(
            said,
            [("Warding", 5000), ("Ambush", 3000), ("Smite", 1500), ("Descent", 2000),
             ("Charge", 1000)],
        )  # fmt: skip

    def test_the_first_of_two_made_at_once_is_the_one(self) -> None:
        m = combos.monster
        both = self.shots(m(0), m(0), combos.WALL, m(0), apart=SECOND // 2)
        self.assertEqual(both[-1], SMITE, "though the last two are a Charge")

    def test_too_slow_breaks_the_chain(self) -> None:
        m = combos.monster
        self.assertEqual(self.shots(m(0), m(1), m(2), apart=4 * SECOND)[-1], None)
        slow = self.shots(combos.WALL, m(0), apart=2 * SECOND)
        self.assertEqual(slow[-1], None, "Charge is quick")

    def test_a_spiked_wall_never_breaks_one(self) -> None:
        m = combos.monster
        shots = (m(0), combos.WALL, m(1), combos.WALL, m(2))
        self.assertEqual(self.shots(*shots, apart=SECOND * 3 // 2)[-1], AMBUSH)

    def test_a_combo_starts_the_chain_afresh(self) -> None:
        m = combos.monster
        self.assertEqual(self.shots(m(0), m(0), m(0), m(0)), [None, None, SMITE, None])


class DelveTests(unittest.TestCase):
    def test_it_starts_on_the_first_floor_with_its_quest(self) -> None:
        game = Delve(3)
        self.assertEqual((game.floor, game.balls, game.open), (1, 3, False))
        self.assertEqual(game.quest, pick(3, 1))
        self.assertEqual(Delve(3, level=8).balls, 4)
        self.assertEqual(Delve(3, level=5).quest, pick(3, 1, ease=2))

    def test_a_monster_scores_times_the_floor_and_counts(self) -> None:
        game = Delve(1)
        game.quest = Slay(8)
        strike(game, 0)
        self.assertEqual(game.score, MONSTER_POINTS)
        self.assertEqual(game.quest.got, 1)
        game.floor = 3
        strike(game, 1)
        self.assertEqual(game.score, MONSTER_POINTS + 3 * MONSTER_POINTS)

    def test_the_runes_light_and_ward(self) -> None:
        game = Delve(1)
        game.quest = Runes(1)
        light(game, 0)
        light(game, 0)
        self.assertEqual(game.runes, {0})
        light(game, 1)
        light(game, 2)
        self.assertEqual(game.runes, set(), "all three lit, they go out")
        self.assertTrue(game.quest.done)
        self.assertGreaterEqual(game.score, 3 * RUNE_POINTS + WARD_POINTS)

    def test_closed_stairs_are_a_door(self) -> None:
        game = Delve(1)
        self.assertEqual(game.extra_solids(), (stairs.DOOR,))
        place(game, stairs.CENTRE + Vec(0, 2.0), Vec(0, -20))
        run(game, 0.1)
        self.assertEqual(game.score, DOOR_POINTS)
        self.assertGreater(game.ball.velocity.y, 0, "bounced off")
        self.assertEqual(game.floor, 1)

    def test_doing_the_quest_opens_them_and_says_so(self) -> None:
        game = Delve(1)
        game.quest = Slay(1)
        strike(game, 2)
        self.assertTrue(game.open)
        self.assertEqual(game.extra_solids(), ())
        self.assertEqual(game.shown, "The stairs open")
        run(game, 2.0)
        self.assertEqual(game.shown, "", "a moment, then gone")

    def test_down_the_open_stairs_to_the_next_floor(self) -> None:
        game = Delve(5)
        open_stairs(game)
        drop_in(game)
        self.assertEqual((game.floor, game.descended), (2, 1))
        self.assertEqual(game.score, FLOOR_POINTS)
        self.assertEqual(game.quest, pick(5, 2))
        self.assertTrue(game.down)
        self.assertEqual(game.shown, "Floor 2")
        held = game.ball.position
        run(game, stairs.HOLD_SECONDS * 0.9)
        self.assertEqual(game.ball.position, held, "held down the stairs")
        run(game, 0.3)
        self.assertFalse(game.down)
        self.assertGreater(game.ball.position.y, stairs.CENTRE.y + stairs.RADIUS)
        self.assertGreater(game.ball.velocity.y, 0, "kicked back out, down the table")

    def test_a_rune_then_the_stairs_is_a_descent(self) -> None:
        game = Delve(1)
        open_stairs(game)
        light(game, 1)
        before = game.score
        drop_in(game)
        self.assertEqual(game.score - before, 3 * FLOOR_POINTS)
        self.assertEqual(game.shown, "Descent! Floor 2")

    def test_a_combo_scores_and_may_be_the_quest(self) -> None:
        game = Delve(1)
        game.quest = Skill(1, SMITE)
        game.floor = 2
        for _ in range(3):
            strike(game, 1)
        self.assertEqual(game.score, 2 * (3 * MONSTER_POINTS + SMITE.bonus))
        self.assertTrue(game.open)
        self.assertEqual(game.shown, "Smite · The stairs open")

    def test_the_floor_carries_over_from_ball_to_ball(self) -> None:
        game = Delve(1)
        game.floor = 4
        place(game, Vec(9.25, 32.0), Vec(0, 10))
        run(game, 1.0)
        self.assertEqual((game.balls, game.floor), (2, 4))

    def test_the_ball_saver_gives_a_drained_ball_back_once(self) -> None:
        game = Delve(1, level=3)
        game.press(Control.ACTION)
        run(game, 0.5)
        game.release(Control.ACTION)
        self.assertTrue(game.saving)
        place(game, Vec(9.25, 32.0), Vec(0, 10))
        run(game, 0.5)
        self.assertEqual(game.balls, 3, "saved")
        self.assertEqual(game.shown, "Saved!")
        self.assertFalse(game.saving, "once a ball")
        place(game, Vec(9.25, 32.0), Vec(0, 10))
        run(game, 0.5)
        self.assertEqual(game.balls, 2)
        level_one = Delve(1)
        level_one.press(Control.ACTION)
        level_one.release(Control.ACTION)
        self.assertFalse(level_one.saving, "no saver at level 1")

    def test_a_tilt_counts_nothing_and_saves_nothing(self) -> None:
        game = Delve(1, level=5)
        game.quest = Slay(8)
        game.launched()
        place(game, Vec(9, 18), Vec(0, 5))
        for _ in range(3):
            game.press(Control.UP)
            game.release(Control.UP)
        self.assertTrue(game.on_tilt)
        strike(game, 0)
        light(game, 0)
        self.assertEqual((game.score, game.quest.got), (0, 0))
        self.assertEqual(game.chain.shots, [])
        place(game, Vec(9.25, 32.0), Vec(0, 10))
        run(game, 0.5)
        self.assertEqual(game.balls, aid.balls(5) - 1, "a tilted ball isn't saved")

    def test_a_delve_replays_exactly(self) -> None:
        live = Delve(9, level=4)
        live.press(Control.ACTION)
        run(live, 0.9)
        live.release(Control.ACTION)
        for tick in range(8 * STEPS_A_SECOND):
            if tick % 90 == 0:
                live.press(Control.LEFT if tick % 180 else Control.RIGHT)
            if tick % 90 == 20:
                live.release(Control.LEFT)
                live.release(Control.RIGHT)
            live.step()
        again = replay(lambda seed: Delve(seed, level=4), 9, live.inputs, live.ticks)
        self.assertEqual(again.score, live.score)


if __name__ == "__main__":
    unittest.main()
