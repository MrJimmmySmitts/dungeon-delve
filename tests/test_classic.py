"""Tests for the table and the classic's rules: the plunger, the pieces, nudging, draining."""

from __future__ import annotations

import unittest

from arcadekit.collide import closest_on_wall
from arcadekit.core import STEP, STEPS_A_SECOND, Control, Phase, replay
from arcadekit.vector import Vec

from dungeondelve.classic import BANK_POINTS, BUMPER_POINTS, TARGET_POINTS, Pinball
from dungeondelve.table import (
    BALL_RADIUS,
    BALLS,
    BUMPER_KICK,
    BUMPER_RADIUS,
    BUMPERS,
    FLIPPER_UP,
    HEIGHT,
    LANE_X,
    LEFT_SLING,
    REST,
    TARGET_TOPS,
    WIDTH,
    Table,
)


def run(game: Pinball, seconds: float) -> None:
    for _ in range(round(seconds * STEPS_A_SECOND)):
        game.step()


def tap(game: Pinball, control: Control) -> None:
    game.press(control)
    game.release(control)


def launch(game: Pinball, seconds: float) -> None:
    game.press(Control.ACTION)
    run(game, seconds)
    game.release(Control.ACTION)


STILL = Vec()


def place(game: Pinball, at: Vec, velocity: Vec = STILL) -> None:
    """Put the ball in play at ``at``, moving at ``velocity`` (units a second)."""
    game.start()
    game.serving = False
    game.ball.position = at
    game.ball.velocity = velocity * STEP


def bot(game: Pinball) -> None:
    """Flip whichever flipper the ball is coming down onto."""
    ball = game.ball.position
    for bar, control in ((game.left, Control.LEFT), (game.right, Control.RIGHT)):
        reach = bar.pivot + bar.direction(bar.rest) * bar.length
        gap = (ball - closest_on_wall(ball, bar.pivot, reach)).length
        if gap < 1.6 and game.ball.velocity.y > -0.02 and not game.held(control):
            game.press(control)
        elif game.held(control) and (gap > 2.5 or game.ball.velocity.length < 2 * STEP):
            game.release(control)  # away, or cradled: drop it to play on


class PlungerTests(unittest.TestCase):
    def test_it_waits_on_the_plunger(self) -> None:
        game = Pinball(1)
        self.assertTrue(game.serving)
        self.assertEqual(game.ball.position, REST)
        self.assertIs(game.phase, Phase.READY)

    def test_holding_pulls_it_back_and_letting_go_launches(self) -> None:
        launches = []
        for seconds in (0.25, 1.0, 3.0):
            game = Pinball(1)
            game.press(Control.ACTION)
            self.assertIs(game.phase, Phase.PLAYING)
            run(game, seconds)
            self.assertAlmostEqual(game.pull, min(seconds, 1.0), places=5)
            self.assertGreater(game.ball.position.y, REST.y, "drawn back with the plunger")
            game.release(Control.ACTION)
            self.assertFalse(game.serving)
            launches.append(-game.ball.velocity.y)
        self.assertLess(launches[0], launches[1])
        self.assertAlmostEqual(launches[1], launches[2], msg="a full pull is the most")

    def test_a_good_launch_goes_round_onto_the_table(self) -> None:
        game = Pinball(1)
        launch(game, 1.0)
        run(game, 1.0)
        self.assertLess(game.ball.position.x, LANE_X - 1, "out of the lane")
        self.assertFalse(game.serving)

    def test_a_weak_launch_rolls_back_to_the_plunger(self) -> None:
        game = Pinball(1)
        launch(game, 0.1)
        run(game, 3.0)
        self.assertTrue(game.serving)
        self.assertEqual(game.balls, BALLS, "not lost")

    def test_the_gate_keeps_a_falling_ball_out_of_the_lane(self) -> None:
        game = Pinball(1)
        place(game, Vec(19.3, 5.0), Vec(0, 10))
        run(game, 1.5)
        self.assertLess(game.ball.position.x, LANE_X, "turned back onto the table")


class TableTests(unittest.TestCase):
    def test_a_table_leaves_the_scoring_to_its_mode(self) -> None:
        table = Table(1)
        with self.assertRaises(NotImplementedError):
            table.hit("bumper0", Vec(0, 1))
        hooks = (table.extra_solids(), table.holding(), table.drained())
        self.assertEqual(hooks, ((), False, False))

    def test_a_bumper_kicks_and_scores(self) -> None:
        game = Pinball(1)
        bumper = BUMPERS[0]
        place(game, bumper + Vec(0, BUMPER_RADIUS + BALL_RADIUS + 0.3), Vec(0, -20))
        run(game, 0.05)
        self.assertEqual(game.score, BUMPER_POINTS)
        self.assertTrue(game.lit_bumper(0))
        self.assertGreater(game.ball.velocity.y / STEP, BUMPER_KICK * 0.9, "kicked away")
        run(game, 0.5)
        self.assertFalse(game.lit_bumper(0), "the light goes out")

    def test_a_slingshot_fires_on_a_hit_not_a_roll(self) -> None:
        top, _bottom, inner = LEFT_SLING
        face = (top + inner) * 0.5
        out = (inner - top).perpendicular().normalised()
        out = out if out.x > 0 else -out
        game = Pinball(1)
        place(game, face + out * 1.0, -out * 20)
        run(game, 0.06)
        self.assertEqual(game.score, 10)
        self.assertGreater(game.ball.velocity.dot(out) / STEP, 20)

    def test_lighting_every_target_raises_the_multiplier(self) -> None:
        game = Pinball(1)
        for index, top in enumerate(TARGET_TOPS):
            place(game, Vec(2.0, top + 0.7), Vec(-20, 0))
            run(game, 0.15)
            self.assertNotIn(index, game.lit) if index == 2 else self.assertIn(index, game.lit)
        self.assertEqual(game.score, 3 * TARGET_POINTS + BANK_POINTS)
        self.assertEqual(game.multiplier, 2)
        place(game, Vec(2.0, TARGET_TOPS[0] + 0.7), Vec(-20, 0))
        run(game, 0.15)
        self.assertEqual(game.score, 3 * TARGET_POINTS + BANK_POINTS + 2 * TARGET_POINTS)

    def test_the_flippers_answer_their_keys(self) -> None:
        game = Pinball(1)
        game.press(Control.LEFT)
        run(game, 0.1)
        self.assertEqual(game.left.angle, FLIPPER_UP)
        self.assertFalse(game.right.raised)
        game.release(Control.LEFT)
        run(game, 0.3)
        self.assertFalse(game.left.raised)

    def test_a_flipper_sends_the_ball_up_the_table(self) -> None:
        game = Pinball(1)
        bar = game.left
        place(game, bar.pivot + bar.direction() * 2.4 + Vec(0, -0.9))
        game.press(Control.LEFT)
        run(game, 0.15)
        self.assertLess(game.ball.velocity.y / STEP, -30, "a strong shot")

    def test_nudging_jolts_and_too_much_tilts(self) -> None:
        game = Pinball(1)
        place(game, Vec(9, 18), Vec(0, 5))
        before = game.ball.velocity
        tap(game, Control.UP)
        self.assertLess(game.ball.velocity.y, before.y)
        self.assertFalse(game.warned)
        tap(game, Control.UP)
        self.assertTrue(game.warned)
        run(game, 3.0)
        self.assertFalse(game.warned, "it cools off")
        place(game, Vec(9, 18), Vec(0, 5))
        for _ in range(3):
            tap(game, Control.UP)
        self.assertTrue(game.on_tilt)
        game.press(Control.LEFT)
        self.assertFalse(game.left.held, "dead flippers")
        game.release(Control.LEFT)
        score = game.score
        place(game, BUMPERS[0] + Vec(0, 2.0), Vec(0, -20))
        run(game, 0.1)
        self.assertEqual(game.score, score, "nothing scores")

    def test_a_drained_ball_is_lost_and_the_last_ends_it(self) -> None:
        game = Pinball(1)
        place(game, Vec(9.25, 32.0), Vec(0, 10))
        game.multiplier = 3
        run(game, 1.0)
        self.assertEqual(game.balls, BALLS - 1)
        self.assertTrue(game.serving)
        self.assertEqual(game.multiplier, 1, "the multiplier is for one ball")
        for _ in range(BALLS - 1):
            place(game, Vec(9.25, 32.0), Vec(0, 10))
            run(game, 1.0)
        self.assertTrue(game.over)
        self.assertFalse(game.won)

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

    def test_a_game_replays_exactly(self) -> None:
        live = Pinball(9)
        launch(live, 0.8)
        for tick in range(6 * STEPS_A_SECOND):
            if tick % 50 == 0:
                tap(live, Control.UP)
            bot(live)
            live.step()
        again = replay(Pinball, 9, live.inputs, live.ticks)
        self.assertEqual(again.ball.position, live.ball.position)
        self.assertEqual((again.score, again.balls), (live.score, live.balls))


if __name__ == "__main__":
    unittest.main()
