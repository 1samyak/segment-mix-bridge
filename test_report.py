import unittest
import json
from copy import deepcopy
from decimal import Decimal
from pathlib import Path

from segment_mix_bridge import analyze


class TestReport(unittest.TestCase):
    def fixture(self):
        return json.loads(Path(__file__).with_name("example.json").read_text())

    def test_bridge(self):
        r=analyze(self.fixture());self.assertTrue(r["reconciled"]);self.assertEqual(r["bridge_residual"],0)
        self.assertEqual(r["segment_revenue_effect"],Decimal(5));self.assertEqual(r["segment_margin_effect"],Decimal(6))
    def test_reconciling_change(self):
        r=analyze(self.fixture());self.assertEqual(r["unallocated_profit_effect"],Decimal(-2));self.assertEqual(r["reported_profit_change"],Decimal(9))
    def test_mismatched_reported(self):
        d=self.fixture();d["current"]["reported_profit"]=35
        r=analyze(d);self.assertFalse(r["reconciled"]);self.assertEqual(r["bridge_residual"],Decimal(1))
    def test_new_segment(self):
        d=self.fixture();d["segments"][0]["prior_revenue"]=0;d["segments"][0]["prior_profit"]=0
        self.assertEqual(analyze(d)["segments"][0]["revenue_effect_at_prior_margin"],0)
    def test_nonzero_profit_at_zero_revenue(self):
        d=self.fixture();d["segments"][0]["prior_revenue"]=0
        with self.assertRaises(ValueError):analyze(d)
    def test_duplicate(self):
        d=self.fixture();d["segments"].append(d["segments"][0])
        with self.assertRaises(ValueError):analyze(d)
    def test_negative_profit(self):
        d=self.fixture();d["segments"][0]["prior_profit"]=-10
        self.assertEqual(analyze(d)["segments"][0]["prior_margin"],Decimal("-.1"))

if __name__ == "__main__":
    unittest.main()
