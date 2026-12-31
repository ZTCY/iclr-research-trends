"""Regression checks for the post-decision ICLR 2027 mirror."""

import sys
import unittest
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from update_iclr2027 import select_population


class DecisionsTest(unittest.TestCase):
    def setUp(self):
        self.frame = pd.DataFrame({
            "forum": list("abcde"),
            "status": ["under_review"] * 3 + ["withdrawn", "desk_rejected"],
            "decision": ["Accept", "Reject", "Conditional Accept", "Accept", ""],
        })

    def test_only_unconditional_accepts(self):
        papers, outcomes = select_population(self.frame)
        self.assertEqual(papers.forum.tolist(), ["a"])
        self.assertEqual(outcomes, {
            "Accept": 1, "Reject": 1, "Conditional Accept": 1,
            "Withdrawn": 1, "Desk Rejected": 1,
        })

    def test_incomplete_decisions_never_fall_back_to_submissions(self):
        for decision in ["", "Pending", None]:
            self.frame.loc[2, "decision"] = decision
            with self.assertRaises(ValueError):
                select_population(self.frame)

    def test_no_duplicate_forums(self):
        with self.assertRaises(ValueError):
            select_population(pd.concat([self.frame, self.frame]))
