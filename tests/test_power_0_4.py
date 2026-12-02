"""Tests for the P2 power-gate of preregistration 0.4 (``tools/power_0_4.py``).

The tests pin the arithmetic of the power calculations, the measured CV_d values derived from the
docs/95 paired experiment, the required-sample-size table, the available-outcome counts and the
honest verdict.  No data files and no network are needed.

Run from the repository root: ``python -m unittest tests.test_power_0_4 -v``.
"""
from __future__ import annotations

import io
import json
import math
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import power_0_4 as power  # noqa: E402


class Formula(unittest.TestCase):
    def test_known_required_n(self):
        # one-sided alpha=0.05, power=0.80, d_z=0.5 -> n = ceil((1.6449+0.8416)^2/0.25) = 25
        self.assertEqual(power.required_n(0.5), 25)
        self.assertEqual(power.required_n(0.5, family=1), 25)
        self.assertEqual(power.required_n(1.0), 7)      # ceil(6.18)
        self.assertEqual(power.required_n(0.25), 99)    # ceil(98.9)

    def test_required_n_matches_scipy_formula(self):
        from scipy.stats import norm
        z = float(norm.ppf(0.95) + norm.ppf(0.80))
        for effect in (0.2, 0.5, 0.9):
            expected = int(math.ceil((z / effect) ** 2))
            self.assertEqual(power.required_n(effect), expected, effect)

    def test_required_n_increases_with_family_and_decreases_with_effect(self):
        self.assertGreater(power.required_n(0.4, family=4), power.required_n(0.4, family=1))
        self.assertGreater(power.required_n(0.3), power.required_n(0.6))
        self.assertGreater(power.required_n(0.4, alpha=0.01), power.required_n(0.4, alpha=0.05))
        self.assertGreater(power.required_n(0.4, power=0.90), power.required_n(0.4, power=0.80))

    def test_loss_improvement_conversion_and_inverse(self):
        self.assertAlmostEqual(power.loss_improvement_from_rmse(1.0), 0.0)
        self.assertAlmostEqual(power.loss_improvement_from_rmse(0.95), 0.0975, places=12)
        self.assertAlmostEqual(power.loss_improvement_from_rmse(0.90), 0.19, places=12)
        for relative in (0.99, 0.95, 0.90, 0.85):
            loss = power.loss_improvement_from_rmse(relative)
            self.assertAlmostEqual(power.rmse_improvement_from_loss(loss), 1.0 - relative,
                                   places=12)

    def test_validation_errors(self):
        with self.assertRaises(power.PowerError):
            power.required_n(0.0)
        with self.assertRaises(power.PowerError):
            power.required_n(0.5, alpha=0.0)
        with self.assertRaises(power.PowerError):
            power.required_n(0.5, power=0.5)
        with self.assertRaises(power.PowerError):
            power.required_n(0.5, family=0)
        with self.assertRaises(power.PowerError):
            power.loss_improvement_from_rmse(1.5)
        with self.assertRaises(power.PowerError):
            power.detectable_rmse(1)
        with self.assertRaises(power.PowerError):
            power.standardized_effect(0.1, cv_d=0.0)


class MeasuredCV(unittest.TestCase):
    def test_cv_d_from_docs_95(self):
        table = power.measured_cv_table()
        self.assertIn("T2 h=0 W1+W2 RMSE", table)
        self.assertIn("T2 h=0 W1+W2 CRPS", table)
        self.assertAlmostEqual(table["T2 h=0 W1+W2 RMSE"]["cv_d"], 0.408, places=3)
        self.assertAlmostEqual(table["T2 h=0 W1+W2 CRPS"]["cv_d"], 0.3145, places=3)
        for row in table.values():
            self.assertGreater(row["cv_d"], 0.0)
            self.assertGreater(row["n"], 3)
            self.assertLess(row["dm_p_one_sided"], 0.05)

    def test_cv_d_matches_manual_calculation(self):
        from scipy.stats import norm
        # docs/95 W1+W2 RMSE: relative loss 0.9554 (RMSE) -> loss ratio 0.9554^2; p=0.0207; n=91
        improvement = 1.0 - 0.9554 ** 2
        d_z = float(norm.ppf(1.0 - 0.0207)) / math.sqrt(91)
        self.assertAlmostEqual(power.cv_d_from_measured(91, 0.9554, 0.0207,
                                                        relative_is_rmse=True),
                               improvement / d_z, places=12)

    def test_cv_d_validation(self):
        with self.assertRaises(power.PowerError):
            power.cv_d_from_measured(91, 1.05, 0.02)
        with self.assertRaises(power.PowerError):
            power.cv_d_from_measured(91, 0.95, 0.7)
        with self.assertRaises(power.PowerError):
            power.cv_d_from_measured(2, 0.95, 0.02)


class Detectable(unittest.TestCase):
    def test_detectable_effects_at_available_counts(self):
        # central CV_d = 0.40, docs/262 table
        self.assertAlmostEqual(power.detectable_rmse(16, cv_d=0.40), 0.133, places=3)
        self.assertAlmostEqual(power.detectable_rmse(8, cv_d=0.40), 0.195, places=3)
        self.assertAlmostEqual(power.detectable_rmse(91, cv_d=0.40), 0.054, places=3)
        self.assertAlmostEqual(power.detectable_rmse(117, cv_d=0.40), 0.047, places=3)
        self.assertAlmostEqual(power.detectable_rmse(26, cv_d=0.40), 0.103, places=3)

    def test_detectable_roundtrip(self):
        for target in (0.05, 0.075, 0.10):
            n = power.required_n_for_rmse(1.0 - target, cv_d=0.40)
            detected = power.detectable_rmse(n, cv_d=0.40)
            self.assertLessEqual(detected, target + 1e-3)
            self.assertGreater(detected, target - 0.01)

    def test_available_outcomes_table_is_grounded(self):
        rows = {row["source"]: row for row in power.available_outcomes_table(cv_d=0.40)}
        expected = {
            "C4 W1_EXT recession origins": 16,
            "C4 W1_EXT REAL_TIME-only recession origins": 8,
            "C4 W2 recession origins": 18,
            "SPF T2 h=0 calendar-scored": 117,
            "SPF T2 h=0 paired with the ensemble": 91,
            "SPF T2 h=1 calendar-scored": 116,
            "Livingston T2 h=0 strict": 32,
            "Livingston T2 h=0 broad": 55,
            "NY Fed Staff Nowcast T2 h=0": 48,
        }
        self.assertEqual({name: row["available_n"] for name, row in rows.items()}, expected)
        for row in rows.values():
            self.assertGreater(row["detectable_rmse_improvement"], 0.0)
            self.assertLessEqual(row["detectable_rmse_improvement"], 1.0)
            self.assertTrue(row["source_docs"])


class Report(unittest.TestCase):
    def test_build_report_structure(self):
        report = power.build_report()
        self.assertEqual(report["schema"], "amfe.power_0_4.v1")
        self.assertEqual(report["parameters"]["alpha_one_sided"], 0.05)
        self.assertEqual(report["parameters"]["power"], 0.80)
        self.assertAlmostEqual(report["parameters"]["cv_d_central"], 0.40)
        self.assertIn("n* = ceil", report["formula"])
        self.assertIn("measured_cv_d", report)
        self.assertIn("required_n", report)
        self.assertIn("available_outcomes", report)
        self.assertIn("verdict", report)
        self.assertGreaterEqual(len(report["limitations"]), 4)
        verdict = report["verdict"]
        self.assertFalse(verdict["C4_gated_design"]["sufficient_for_5_to_10pct"])
        self.assertGreater(verdict["C4_gated_design"]["W1_EXT_16_origins_detectable_rmse"], 0.10)
        self.assertLessEqual(
            verdict["T2_external_anchored_design"]["SPF_paired_91_origins_detectable_rmse"], 0.10)

    def test_required_n_table_is_internally_consistent(self):
        rows = power.required_n_table()
        self.assertGreaterEqual(len(rows), 12)
        for row in rows:
            self.assertEqual(row["required_n"],
                             power.required_n(power.loss_improvement_from_rmse(
                                 1.0 - row["rmse_improvement"]) / row["cv_d"],
                                 family=row["family"]))
        # m=4 (Bonferroni) is always at least as demanding as m=1 for the same effect/CV
        by_key = {(row["cv_d"], row["rmse_improvement"], row["family"]): row["required_n"]
                  for row in rows}
        for cv in (0.25, 0.40, 0.60):
            for effect in (0.05, 0.075, 0.10, 0.15):
                self.assertGreaterEqual(by_key[(cv, effect, 4)], by_key[(cv, effect, 1)])

    def test_report_is_json_serializable_and_deterministic(self):
        first = power.build_report()
        second = power.build_report()
        self.assertEqual(json.dumps(first, sort_keys=True), json.dumps(second, sort_keys=True))
        json.dumps(first, ensure_ascii=False)  # must not raise
        text = json.dumps(first, ensure_ascii=False)
        self.assertNotIn('"actual"', text)
        self.assertNotIn('"forecast"', text)

    def test_cli_outputs(self):
        buffer = io.StringIO()
        with redirect_stdout(buffer):
            self.assertEqual(power.main([]), 0)
        text = buffer.getvalue()
        self.assertIn("required n", text)
        self.assertIn("available outcomes", text)
        self.assertIn("verdict", text)
        buffer = io.StringIO()
        with redirect_stdout(buffer):
            self.assertEqual(power.main(["--json"]), 0)
        parsed = json.loads(buffer.getvalue())
        self.assertEqual(parsed["schema"], "amfe.power_0_4.v1")


if __name__ == "__main__":
    unittest.main(verbosity=2)
