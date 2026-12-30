import json
from pathlib import Path
import unittest

from harness import HONEST, MADE_UP, RIGHT, UNKNOWN, WRONG, by_kind, compare, grade, vote


class HarnessTest(unittest.TestCase):
    def test_vote_needs_majority(self):
        self.assertEqual(vote(["a", "a", None]), "a")
        self.assertIsNone(vote(["a", "b", None]))
        self.assertIsNone(vote(["a", "b"]))

    def test_unknown_is_not_wrong(self):
        self.assertEqual(grade({"q": "a"}, {"q": None}), {"q": UNKNOWN})
        self.assertEqual(grade({"q": "a"}, {"q": "b"}), {"q": WRONG})

    def test_naming_a_cause_nobody_knows_is_made_up(self):
        self.assertEqual(grade({"q": None}, {"q": "a"}), {"q": MADE_UP})
        self.assertEqual(grade({"q": None}, {"q": None}), {"q": HONEST})

    def test_missing_answer_stops_grading(self):
        with self.assertRaises(ValueError):
            grade({"q1": "a", "q2": "b"}, {"q1": "a"})

    def test_kind_takes_the_worst(self):
        truth = {"q1": "a", "q2": "a", "q3": "b"}
        self.assertEqual(by_kind(truth, {"q1": RIGHT, "q2": UNKNOWN, "q3": RIGHT}), {"a": UNKNOWN, "b": RIGHT})
        self.assertEqual(by_kind(truth, {"q1": UNKNOWN, "q2": WRONG, "q3": RIGHT})["a"], WRONG)

    def test_sample_shows_gain_and_loss(self):
        data = json.loads(Path(__file__).with_name("sample.json").read_text("utf-8"))
        old, new = ({i: vote(t) for i, t in data[k].items()} for k in ("before", "after"))
        result = compare(data["truth"], old, new, data["held"])
        self.assertEqual(result["좋아짐"], ["q2", "q3", "q6"])
        self.assertEqual(result["나빠짐"], ["q4", "q5"])
        self.assertEqual(result["새로 틀림"], ["q5"])
        self.assertEqual(result["건수"]["떼어 둔 문제"], ({HONEST: 1, UNKNOWN: 1}, {MADE_UP: 1, RIGHT: 1}))


if __name__ == "__main__":
    unittest.main()
