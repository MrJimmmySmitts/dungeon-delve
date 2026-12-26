"""Tests for the old table: what its parts are worth, and that it plays as a table should."""

from __future__ import annotations

import unittest

from arcadekit.collide import closest_on_wall
from arcadekit.core import STEP, STEPS_A_SECOND, Control, replay
from arcadekit.vector import Vec
from shots import MONSTERS, RUNES, aim, place, run, shoot

from dungeondelve.classic import BANK_POINTS, BUMPER_POINTS, MOST_TIMES, TARGET_POINTS, Pinball
from dungeondelve.table import HEIGHT, LANE_X, WIDTH


def bot(game: Pinball) -> None:
    """Flip whichever flipper the ball is coming down onto."""
    ball = game.ball.position
    for bar, control in zip(game.flippers, (Control.LEFT, Control.RIGHT), strict=True):
        reach = bar.pivot + bar.direction(bar.rest) * bar.length
        gap = (ball - closest_on_wall(ball, bar.pivot, reach)).length
        if gap < 1.6 and game.ball.velocity.y > -0.02 and not game.held(control):
            game.press(control)
        elif game.held(control) and (gap > 2.5 or game.ball.velocity.length < 2 * STEP):
            game.release(control)  # away, or cradled: drop it to play on


class TableTests(unittest.TestCase):
    def test_a_full_launch_goes_round_onto_the_table_and_a_weak_one_rolls_back(self) -> None:
        for seconds, waits in ((1.0, False), (0.1, True)):
            game = Pinball(1)
            game.press(Control.ACTION)
            run(game, seconds)
            game.release(Control.ACTION)
            run(game, 1.0 if not waits else 3.0)
            self.assertIs(game.serving, waits)
            self.assertEqual(game.ball.position.x < LANE_X - 1, not waits)
            self.assertEqual(game.balls, 3, "not lost")

    def test_the_gate_keeps_a_falling_ball_out_of_the_lane(self) -> None:
        game = Pinball(1)
        place(game, Vec(19.3, 5.0), Vec(0, 10))
        run(game, 1.5)
        self.assertLess(game.ball.position.x, LANE_X, "turned back onto the table")

    def test_a_flipper_sends_the_ball_up_the_table(self) -> None:
        game = Pinball(1)
        bar = game.flippers[0]
        place(game, bar.pivot + bar.direction() * 2.4 + Vec(0, -0.9))
        game.press(Control.LEFT)
        run(game, 0.15)
        self.assertLess(game.ball.velocity.y / STEP, -30, "a strong shot")

    def test_the_ball_stays_on_the_table_and_a_player_can_score(self) -> None:
        total = 0
        for seed in range(3):
            game = Pinball(seed)
            power = 0.6 + 0.15 * seed
            for _ in range(60 * STEPS_A_SECOND):
                if game.serving and not game.held(Control.ACTION):
                    game.press(Control.ACTION)
                if game.serving and game.pull >= power:
                    game.release(Control.ACTION)
                bot(game)
                game.step()
                ball = game.ball.position
                if ball.y < HEIGHT:  # (below the table, it's draining)
                    self.assertTrue(-0.05 < ball.x < WIDTH + 0.05 and ball.y > -0.05, ball)
                if game.over:
                    break
            total += game.score
        self.assertGreater(total, 1000)


class ClassicTests(unittest.TestCase):
    def test_what_each_part_is_worth(self) -> None:
        for shot, worth in ((MONSTERS[0], BUMPER_POINTS), ("wall", 10), (RUNES[0], TARGET_POINTS)):
            game = Pinball(1)
            aim(game, shot)
            run(game, 0.1)
            self.assertEqual(game.score, worth, shot)

    def test_a_target_lit_again_is_worth_little(self) -> None:
        game = Pinball(1)
        shoot(game, RUNES[0], RUNES[0], apart=0.15)
        self.assertEqual(game.score, TARGET_POINTS + 50)

    def test_lighting_every_target_raises_the_multiplier(self) -> None:
        game = Pinball(1)
        shoot(game, *RUNES, apart=0.15)
        self.assertEqual(game.score, 3 * TARGET_POINTS + BANK_POINTS)
        self.assertEqual(game.times, 2)
        self.assertEqual(game.lights[0].lit, set(), "all three lit, they go out")
        shoot(game, RUNES[0], apart=0.15)
        self.assertEqual(game.score, 3 * TARGET_POINTS + BANK_POINTS + 2 * TARGET_POINTS)

    def test_the_multiplier_goes_up_to_five_until_the_ball_drains(self) -> None:
        game = Pinball(1)
        for _ in range(MOST_TIMES + 1):
            shoot(game, *RUNES, apart=0.15)
        self.assertEqual(game.times, 5)
        shoot(game, RUNES[1], apart=0.15)
        place(game, Vec(9.25, 32.0), Vec(0, 10))
        run(game, 1.0)
        self.assertEqual((game.times, game.lights[0].lit, game.balls), (1, set(), 2))

    def test_the_last_ball_ends_it(self) -> None:
        game = Pinball(1)
        for _ in range(3):
            self.assertFalse(game.over)
            place(game, Vec(9.25, 32.0), Vec(0, 10))
            run(game, 1.0)
        self.assertTrue(game.over)
        self.assertFalse(game.won)

    def test_a_game_replays_exactly(self) -> None:
        live = Pinball(9)
        live.press(Control.ACTION)
        run(live, 0.8)
        live.release(Control.ACTION)
        for tick in range(6 * STEPS_A_SECOND):
            if tick % 50 == 0:
                live.press(Control.UP)
                live.release(Control.UP)
            bot(live)
            live.step()
        again = replay(Pinball, 9, live.inputs, live.ticks)
        self.assertEqual(again.ball.position, live.ball.position)
        self.assertEqual((again.score, again.balls), (live.score, live.balls))


if __name__ == "__main__":
    unittest.main()
