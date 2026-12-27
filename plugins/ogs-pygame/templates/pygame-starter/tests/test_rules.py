"""Rules tests. Run: python -m unittest discover -s tests"""
import unittest

from game.rules import Config, Round, autopilot

STEP = 1 / 60


def play(round_, seconds, intent=None):
    for _ in range(int(seconds / STEP)):
        round_.step(STEP, intent if intent is not None else autopilot(round_))


class Rules(unittest.TestCase):
    def test_autopilot_collects_gems_and_time_ends_the_round(self):
        round_ = Round(Config(round_seconds=3))
        play(round_, 2)
        self.assertGreater(round_.score, 0)
        play(round_, 2)
        self.assertTrue(round_.finished)
        score = round_.score
        play(round_, 1)
        self.assertEqual(round_.score, score, "a finished round does not change")

    def test_same_seed_gives_the_same_round(self):
        first, second = Round(Config(seed=3)), Round(Config(seed=3))
        play(first, 5)
        play(second, 5)
        self.assertEqual((first.score, first.gems), (second.score, second.gems))

    def test_player_stays_inside_the_arena(self):
        round_ = Round()
        play(round_, 10, intent=(5.0, 5.0))
        half = round_.config.player_size / 2
        self.assertEqual(round_.player, [round_.config.width - half, round_.config.height - half])

    def test_restart(self):
        round_ = Round(Config(round_seconds=1))
        play(round_, 2)
        round_.restart()
        self.assertEqual((round_.score, round_.time_left, len(round_.gems)), (0, 1, 5))


if __name__ == "__main__":
    unittest.main()
