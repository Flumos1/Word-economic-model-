"""Inter-model export (tools/intermodel_export.py): schema conformance and fail-closed."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import intermodel_export as ie  # noqa: E402

REPORT = ROOT / "build" / "hormuz_us" / "report.json"


@unittest.skipUnless(REPORT.is_file(), "build/hormuz_us/report.json not present")
class IntermodelExportTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = json.loads(REPORT.read_text(encoding="utf-8"))
        cls.records = ie.build_records(cls.report, "run-12345678", "2026-12-23", "2026-12-23")

    def test_records_nonempty_and_valid(self):
        self.assertGreaterEqual(len(self.records), 10)
        for rec in self.records:
            ie.validate_record(rec)

    def test_all_research_only_no_admission(self):
        for rec in self.records:
            self.assertEqual(rec["status"], "RESEARCH_ONLY")
            self.assertFalse(rec["admission"])
            self.assertEqual(rec["source_model"], "AMFE")
            self.assertIn(rec["target_model"], ("IVM", "DREAM"))

    def test_scenario_records_have_interval(self):
        for rec in self.records:
            if rec["data_class"] != "OBSERVED":
                self.assertIn("interval", rec, rec["export_id"])
                self.assertIsNotNone(rec["interval"].get("low"))
                self.assertIsNotNone(rec["interval"].get("high"))

    def test_sha256_is_report_content_sha256(self):
        for rec in self.records:
            self.assertEqual(rec["sha256"], self.report.get("content_sha256"))

    def test_indicators_present(self):
        ids = {rec["indicator_id"] for rec in self.records}
        for expected in ("brent_usd_bbl", "diesel_usd_gal", "gasoline_usd_gal",
                         "cpi_headline_pp", "household_monthly_cost_usd",
                         "low_income_budget_shock_pct", "social_risk_score_0_100"):
            self.assertIn(expected, ids)

    def test_determinism(self):
        again = ie.build_records(self.report, "run-12345678", "2026-12-23", "2026-12-23")
        self.assertEqual(json.dumps(self.records, sort_keys=True),
                         json.dumps(again, sort_keys=True))

    def test_fail_closed_missing_report(self):
        with self.assertRaises(ie.ExportError):
            ie.load_report(ROOT / "build" / "nonexistent" / "report.json")

    def test_validate_rejects_admission_and_admitted(self):
        rec = dict(self.records[0])
        rec["admission"] = True
        with self.assertRaises(ie.ExportError):
            ie.validate_record(rec)
        rec = dict(self.records[0])
        rec["status"] = "ADMITTED"
        with self.assertRaises(ie.ExportError):
            ie.validate_record(rec)

    def test_validate_rejects_bad_enum_and_missing_interval(self):
        rec = dict(self.records[0])
        rec["data_class"] = "BOGUS"
        with self.assertRaises(ie.ExportError):
            ie.validate_record(rec)
        rec = dict(self.records[0])
        rec["data_class"] = "SCENARIO"
        rec.pop("interval", None)
        with self.assertRaises(ie.ExportError):
            ie.validate_record(rec)

    def test_write_export_roundtrip(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "e.jsonl"
            ie.write_export(self.records, out)
            lines = [json.loads(ln) for ln in out.read_text(encoding="utf-8").splitlines() if ln.strip()]
            self.assertEqual(len(lines), len(self.records))

    def test_cli_check(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "e.jsonl"
            ie.write_export(self.records, out)
            done = subprocess.run([sys.executable, str(ROOT / "tools" / "intermodel_export.py"),
                                   "--check", "--out", str(out)], capture_output=True, text=True)
            self.assertEqual(done.returncode, 0, done.stderr)
            missing = subprocess.run([sys.executable, str(ROOT / "tools" / "intermodel_export.py"),
                                      "--check", "--out", str(Path(tmp) / "nope.jsonl")],
                                     capture_output=True, text=True)
            self.assertEqual(missing.returncode, 2)


if __name__ == "__main__":
    unittest.main()
