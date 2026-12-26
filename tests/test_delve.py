"""Tests for Delve: the floors, their quests, the combos, the stairs and what a level gives."""

from __future__ import annotations

import unittest

from arcadekit.combos import Combo
from arcadekit.core import STEPS_A_SECOND, Control, replay
from arcadekit.deeds import Deed
from arcadekit.goals import Goal
from arcadekit.vector import Vec
from shots import MONSTERS, RUNES, aim, place, run, shoot

from dungeondelve.delve import aid
from dungeondelve.delve.combos import (
    AMBUSH,
    CHARGE,
    COMBOS,
    DESCENT,
    MONSTER,
    RUNE,
    SMITE,
    STAIRS,
    WALL,
    WARDING,
    chain,
)
from dungeondelve.delve.game import Delve
from dungeondelve.delve.places import CRYPT, HALL, place_of
from dungeondelve.delve.quests import ALL_RUNES, COMBO, SKILLS, lair, quest, runes, skill, slay

SECOND = STEPS_A_SECOND


def opened(game: Delve) -> Delve:
    """Do ``game``'s quest."""
    game.quest = slay(1)
    game.quest.did(Deed(MONSTER, 0))
    return game


def drop_in(game: Delve) -> None:
    """Roll the ball over the open stairs."""
    place(game, game.place.stairs.centre + Vec(0, 0.3), Vec(0, -2))
    game.step()


def drain(game: Delve) -> None:
    place(game, Vec(9.25, 32.0), Vec(0, 10))
    run(game, 0.5)


class AidTests(unittest.TestCase):
    def test_the_level_helps_and_never_scores_more(self) -> None:
        self.assertEqual([aid.saver_seconds(n) for n in (1, 2, 3, 6, 9)], [0, 2, 4, 10, 10])
        self.assertEqual([aid.ease(n) for n in (1, 2, 3, 4, 5)], [0, 0, 1, 1, 2])
        self.assertEqual([aid.balls(n) for n in (1, 7, 8)], [3, 3, 4])


class QuestTests(unittest.TestCase):
    def asked(self, floor: int, start: str, ease: int = 0) -> set[int]:
        """Return how much every quest that starts with ``start`` asks on ``floor``."""
        found = [quest(seed, floor, ease) for seed in range(120)]
        return {each.need for each in found if each.text.startswith(start)}

    def test_a_floors_quest_is_the_same_for_the_same_seed(self) -> None:
        first, again = quest(4, 2), quest(4, 2)
        self.assertEqual((first.text, first.need), (again.text, again.need))
        self.assertGreater(len({quest(seed, 2).text for seed in range(40)}), 2)

    def test_no_skill_is_asked_before_floor_three(self) -> None:
        self.assertEqual([self.asked(floor, "Show") for floor in (1, 2, 3)], [set(), set(), {1}])
        said = {quest(seed, 3).text for seed in range(300)}
        skills = {text.removeprefix("Show your skill: ") for text in said if "skill" in text}
        self.assertEqual(skills, {"Ambush", "Smite", "Warding", "Charge"})
        self.assertNotIn(DESCENT, SKILLS, "Descent needs the stairs open already")

    def test_deeper_floors_ask_more(self) -> None:
        for start, floors in (
            ("Slay", {1: 8, 2: 10, 7: 20, 30: 20}),
            ("Light", {1: 1, 3: 1, 4: 2, 7: 3, 30: 3}),
            ("Clear", {1: 2, 3: 2, 4: 3, 10: 5}),
        ):
            found = {floor: self.asked(floor, start) for floor in floors}
            self.assertEqual(found, {floor: {need} for floor, need in floors.items()}, start)

    def test_the_level_eases_them(self) -> None:
        for start, eased in (
            ("Slay", {1: 18, 4: 12, 99: 4}),
            ("Light", {1: 3, 2: 2, 99: 1}),
            ("Clear", {1: 4, 2: 3, 99: 1}),
        ):
            found = {ease: self.asked(7, start, ease) for ease in eased}
            self.assertEqual(found, {ease: {need} for ease, need in eased.items()}, start)

    def test_each_kind_counts_its_own(self) -> None:
        everything = [Deed(MONSTER, n) for n in (0, 0, 1, 2)]
        everything += [Deed(RUNE, 1), Deed(WALL), Deed(ALL_RUNES), Deed(COMBO, "Smite")]
        for goal, got in ((slay(9), 4), (runes(9), 1), (lair(9), 1), (skill(SMITE), 1),
                          (skill(AMBUSH), 0)):  # fmt: skip
            for deed in everything:
                goal.did(deed)
            self.assertEqual(goal.got, got, goal.text)

    def test_the_lair_is_all_three(self) -> None:
        goal = lair(1)
        for monster in range(3):
            self.assertFalse(goal.done)
            goal.did(Deed(MONSTER, monster))
        self.assertTrue(goal.done)

    def test_it_says_what_it_asks(self) -> None:
        said = [goal.text for goal in (slay(8), runes(1), runes(2), lair(1), lair(3))]
        self.assertEqual(said, [
            "Slay 8 monsters", "Light the runes", "Light the runes 2 times", "Clear the lair",
            "Clear the lair: 3 on each",
        ])  # fmt: skip
        self.assertEqual(skill(WARDING).text, "Show your skill: Warding")


class ComboTests(unittest.TestCase):
    def made(self, *shots: tuple[str, int], apart: float = 1.0) -> list[Combo | None]:
        going = chain()
        return [going.did(Deed(kind, which), round((n + 1) * apart * SECOND))
                for n, (kind, which) in enumerate(shots)]  # fmt: skip

    def test_each_named_combo(self) -> None:
        m, r = MONSTER, RUNE
        for combo, shots in (
            (AMBUSH, ((m, 0), (m, 1), (m, 2))),
            (SMITE, ((m, 1), (m, 1), (m, 1))),
            (WARDING, ((r, 2), (r, 0), (r, 1))),
            (CHARGE, ((WALL, 0), (m, 0))),
            (DESCENT, ((r, 0), (STAIRS, 0))),
            (None, ((m, 0), (m, 0), (m, 1))),
            (None, ((r, 0), (r, 0), (r, 1))),
        ):
            self.assertEqual(self.made(*shots)[-1], combo)

    def test_each_ones_name_and_bonus(self) -> None:
        self.assertEqual({combo.name: combo.worth for combo in COMBOS},
                         {"Warding": 5000, "Ambush": 3000, "Smite": 1500, "Descent": 2000,
                          "Charge": 1000})  # fmt: skip

    def test_the_first_of_two_made_at_once_is_the_one(self) -> None:
        m = MONSTER
        both = self.made((m, 0), (m, 0), (WALL, 0), (m, 0), apart=0.5)
        self.assertEqual(both[-1], SMITE, "though the last two are a Charge")

    def test_too_slow_breaks_the_chain(self) -> None:
        three = ((MONSTER, 0), (MONSTER, 1), (MONSTER, 2))
        self.assertEqual(self.made(*three, apart=3.0)[-1], AMBUSH)
        self.assertIsNone(self.made(*three, apart=3.1)[-1])
        self.assertIsNone(self.made((WALL, 0), (MONSTER, 0), apart=1.1)[-1], "Charge is quick")

    def test_a_spiked_wall_never_breaks_one(self) -> None:
        shots = ((MONSTER, 0), (WALL, 0), (MONSTER, 1), (WALL, 0), (MONSTER, 2))
        self.assertEqual(self.made(*shots, apart=1.5)[-1], AMBUSH)


def crypt(game: Delve) -> Delve:
    """Go down ``game``'s stairs to floor 3, and out onto the table there."""
    for _ in range(2):
        opened(game)
        drop_in(game)
        run(game, 1.3)
    return game


class CryptTests(unittest.TestCase):
    def test_every_third_floor_is_the_crypt(self) -> None:
        self.assertEqual([n for n in range(1, 13) if place_of(n) is CRYPT], [3, 6, 9, 12])
        self.assertIs(place_of(1), HALL)

    def test_the_party_plays_on_there_and_back_in_the_hall_after(self) -> None:
        game = Delve(5)
        self.assertIs(game.table, HALL.table)
        opened(game)
        drop_in(game)
        run(game, 1.3)
        opened(game)
        game.score = 700
        drop_in(game)
        self.assertEqual((game.floor, game.place, game.table), (3, CRYPT, CRYPT.table))
        self.assertEqual((game.score, game.balls), (2700, 3), "all else carries on")
        self.assertEqual((game.extras(), game.holes()), ((CRYPT.door,), ()))
        run(game, 1.3)
        opened(game)
        self.assertEqual((game.extras(), game.holes()), ((), (CRYPT.stairs,)))
        drop_in(game)
        self.assertEqual((game.floor, game.table), (4, HALL.table))

    def test_the_ball_comes_out_striking_nobody(self) -> None:
        game = opened(Delve(5))
        drop_in(game)
        run(game, 1.3)
        opened(game)
        drop_in(game)
        score = game.score
        run(game, 1.1)
        self.assertIsNone(game.caught)
        self.assertEqual(game.score, score)

    def test_its_four_monsters_runes_and_door_are_worth_the_same(self) -> None:
        for shot, worth in (("monster3", 100), ("rune1", 500), ("stairs", 25)):
            game = crypt(Delve(1))
            before = game.score
            aim(game, shot)
            run(game, 0.1)
            self.assertEqual(game.score - before, 3 * worth, shot)

    def test_its_third_spiked_wall_kicks_and_scores(self) -> None:
        game = crypt(Delve(1))
        before = game.score
        place(game, Vec(2.2, 14.6), Vec(-20, 0))
        run(game, 0.1)
        self.assertEqual(game.score - before, 3 * 10)
        self.assertGreater(game.ball.velocity.x, 0)

    def test_its_lair_is_all_four(self) -> None:
        lairs = [q for q in (quest(seed, 3) for seed in range(80)) if q.text.startswith("Clear")]
        for monster in range(4):
            self.assertFalse(lairs[0].done)
            for _ in range(lairs[0].need):
                lairs[0].did(Deed(MONSTER, monster))
        self.assertTrue(lairs[0].done)

    def test_the_ball_never_sticks_there(self) -> None:
        for seed in range(6):
            game = crypt(Delve(seed))
            place(game, Vec(3.0 + 2.2 * seed, 1.5), Vec(3 - seed, 0))
            for _ in range(40):
                if game.serving:
                    break
                run(game, 1.0)
            self.assertTrue(game.serving, "it drains in the end, with nobody at the flippers")


class DelveTests(unittest.TestCase):
    def test_it_starts_on_the_first_floor_with_its_quest(self) -> None:
        game = Delve(3)
        self.assertEqual((game.floor, game.balls, game.open), (1, 3, False))
        self.assertEqual(game.quest.text, quest(3, 1).text)
        self.assertEqual(Delve(3, level=8).balls, 4)
        for seed in range(6):
            eased = Delve(seed, level=5).quest
            self.assertEqual(eased.text, quest(seed, 1, ease=2).text)

    def test_what_each_part_is_worth_times_the_floor(self) -> None:
        for shot, worth in ((MONSTERS[0], 100), ("wall", 10), (RUNES[0], 500), ("stairs", 25)):
            for floor in (1, 3):
                game = Delve(1)
                game.times = floor
                aim(game, shot)
                run(game, 0.1)
                self.assertEqual(game.score, floor * worth, shot)

    def test_the_runes_light_and_ward(self) -> None:
        game = Delve(1)
        game.quest = runes(1)
        shoot(game, RUNES[0], RUNES[1], RUNES[1], apart=0.15)
        self.assertEqual((game.lights[0].lit, game.score), ({0, 1}, 1050))
        shoot(game, RUNES[2], apart=0.15)
        self.assertEqual(game.lights[0].lit, set(), "all three lit, they go out")
        self.assertTrue(game.open)
        self.assertEqual(game.score, 1050 + 500 + 2000, "no Warding: one was lit twice")

    def test_a_closed_door_turns_the_ball_back(self) -> None:
        game = Delve(1)
        self.assertEqual((game.extras(), game.holes()), ((HALL.door,), ()))
        aim(game, "stairs")
        run(game, 0.1)
        self.assertGreater(game.ball.velocity.y, 0, "bounced off")
        self.assertEqual(game.floor, 1)

    def test_a_plain_wall_is_worth_nothing(self) -> None:
        game = Delve(1)
        place(game, Vec(1.5, 22.0), Vec(-20, 0))
        run(game, 0.1)
        self.assertGreater(game.ball.velocity.x, 0, "bounced off")
        self.assertEqual(game.score, 0)

    def test_doing_the_quest_opens_them_and_says_so_once(self) -> None:
        game = Delve(1)
        game.quest = slay(1)
        shoot(game, MONSTERS[2], apart=0.05)
        self.assertEqual((game.extras(), game.holes()), ((), (HALL.stairs,)))
        self.assertEqual(game.shown, "The stairs open")
        run(game, 2.0)
        shoot(game, MONSTERS[2], apart=0.05)
        self.assertEqual(game.shown, "", "a moment, then gone")

    def test_down_the_open_stairs_to_the_next_floor(self) -> None:
        game = opened(Delve(5))
        game.lights[0].hit(1)
        drop_in(game)
        self.assertEqual((game.floor, game.score, game.shown), (2, 1000, "Floor 2"))
        self.assertEqual((game.quest.text, game.open), (quest(5, 2).text, False))
        self.assertEqual(game.lights[0].lit, set())
        run(game, 0.9)
        self.assertEqual(game.ball.position, HALL.stairs.centre, "held down the stairs")
        run(game, 0.3)
        self.assertIsNone(game.caught)
        self.assertGreater(game.ball.velocity.y, 0, "kicked back out, down the table")
        opened(game)
        drop_in(game)
        self.assertEqual((game.floor, game.score), (3, 3000), "times the floor left")

    def test_the_next_floor_is_eased_too(self) -> None:
        for seed in range(6):
            game = opened(Delve(seed, level=5))
            drop_in(game)
            self.assertEqual(game.quest.text, quest(seed, 2, ease=2).text)

    def test_a_rune_then_the_stairs_is_a_descent(self) -> None:
        game = opened(Delve(1))
        shoot(game, RUNES[1], apart=0.15)
        drop_in(game)
        self.assertEqual(game.score, 500 + 1000 + 2000, "on the floor left")
        self.assertEqual(game.shown, "Descent! Floor 2")

    def test_a_combo_scores_and_may_be_the_quest(self) -> None:
        game = Delve(1)
        game.quest = skill(SMITE)
        game.times = 2
        shoot(game, *[MONSTERS[1]] * 3, apart=0.05)
        self.assertEqual(game.score, 2 * (3 * 100 + 1500))
        self.assertEqual(game.shown, "Smite · The stairs open")

    def test_a_combo_and_the_quest_done_together_are_both_said(self) -> None:
        game = Delve(1)
        game.quest = runes(1)
        shoot(game, *RUNES, apart=0.15)
        run(game, 0)
        self.assertEqual(game.shown, "Warding · The stairs open")

    def test_the_floor_carries_over_from_ball_to_ball(self) -> None:
        game = Delve(1)
        game.times = 4
        drain(game)
        self.assertEqual((game.balls, game.floor), (2, 4))

    def test_the_ball_saver_gives_a_drained_ball_back_once(self) -> None:
        game = Delve(1, level=3)
        game.press(Control.ACTION)
        run(game, 0.5)
        game.release(Control.ACTION)
        self.assertTrue(game.saving)
        drain(game)
        self.assertEqual((game.balls, game.shown), (3, "Saved!"))
        drain(game)
        self.assertEqual(game.balls, 2, "once a launch")

    def test_no_saver_at_level_one_and_none_after_the_stairs(self) -> None:
        for level, saves in ((1, False), (2, True)):
            game = Delve(1, level)
            game.launched()
            self.assertIs(game.saving, saves)
        opened(game)
        drop_in(game)
        self.assertFalse(game.saving)

    def test_a_tilt_counts_nothing_and_saves_nothing(self) -> None:
        game = Delve(1, level=5)
        game.quest = slay(8)
        game.launched()
        game.nudged.tilted = True
        shoot(game, MONSTERS[0], RUNES[0], "wall")
        self.assertEqual((game.score, game.quest.got, game.chain.run), (0, 0, []))
        drain(game)
        self.assertEqual(game.balls, 2, "a tilted ball isn't saved")

    def test_a_goal_of_any_sort_will_do(self) -> None:
        class Knocks(Goal):
            """Something no quest asks yet."""

            count = 0

            def did(self, deed: Deed) -> None:
                self.count += deed.kind == WALL

        game = Delve(1)
        game.quest = Knocks(1, "Hit a spiked wall")
        shoot(game, "wall")
        self.assertTrue(game.open)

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
        self.assertEqual((again.score, again.ball.position), (live.score, live.ball.position))


if __name__ == "__main__":
    unittest.main()
