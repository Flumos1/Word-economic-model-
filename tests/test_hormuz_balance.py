"""Проверка расхода, хронологии и премии на 45-дневном горизонте."""
import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from hormuz_balance import balance, price_snapshot


class TestHormuzBalance(unittest.TestCase):
    def test_price_source(self):
        snap = price_snapshot()
        self.assertEqual((snap["date"], snap["spot"], snap["observations"]),
                         ("2026-11-24", 91.8, 9137))

    def test_weight_and_premium(self):
        s = price_snapshot()
        x = balance(0.35, s)
        a, b = x["monthly_usd"]
        self.assertAlmostEqual(x["mean_usd"], (30.4375*a + 14.5625*b)/45, places=5)
        self.assertAlmostEqual(x["mean_usd"] - balance(0.35, s, 0)["mean_usd"], 12)
        self.assertEqual(x["flow_loss_mbd"], 7.175)
        self.assertIs(x["admission"], False)
        self.assertTrue(all(x["checks"].values()))
        self.assertGreater(balance(0.55, s)["mean_usd"], x["mean_usd"])
        self.assertLess(balance(0.20, s)["mean_usd"], x["mean_usd"])

    def test_reject_invalid(self):
        for share in [0, -0.2, 35, float("nan")]:
            with self.assertRaises(ValueError):
                balance(share, {"spot": 91.8})
