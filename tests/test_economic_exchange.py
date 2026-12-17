"""Offline regression tests for EPI and the IVM demo export."""
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import export_for_ivm as exporter  # noqa: E402


def read(path):
    return json.loads(path.read_bytes())


class EconomicExchange(unittest.TestCase):
    def test_demo_provenance_and_contract(self):
        schema = read(ROOT / "protocols/intermodel_export_schema_v1.json")
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "demo.jsonl"
            self.assertEqual(exporter.export_for_ivm(out), 40)
            manifest = read(out.with_name("manifest.json"))
            rows = [json.loads(line) for line in out.read_bytes().splitlines()]
            self.assertEqual(len(rows), manifest["n_records"])
            self.assertEqual({r["country_iso3"] for r in rows}, set(exporter.IVM_PILOT_ISO3))
            self.assertEqual(len({r["export_id"] for r in rows}), 40)
            digest = hashlib.sha256((ROOT / manifest["source_file"]).read_bytes()).hexdigest()
            self.assertEqual(digest, manifest["source_sha256"])
            self.assertEqual(hashlib.sha256(out.read_bytes()).hexdigest(), manifest["output_sha256"])
            for row in rows:
                self.assertTrue(set(schema["required_fields"]) <= row.keys())
                self.assertEqual(row["schema"], schema["schema"])
                self.assertEqual(row["data_class"], "SCENARIO")
                self.assertEqual(row["status"], "RESEARCH_ONLY")
                self.assertIs(row["admission"], False)
                self.assertEqual(row["sha256"], digest)
                self.assertEqual(row["upstream_run_id"], manifest["run_id"])
                self.assertLess(row["interval"]["low"], row["value"])
                self.assertGreater(row["interval"]["high"], row["value"])

    def test_demo_rejects_mislabelling_and_missing_data_before_writing(self):
        with tempfile.TemporaryDirectory() as tmp:
            source, out = Path(tmp) / "fixture.json", Path(tmp) / "demo.jsonl"
            for error in ("class", "country", "invalid_value"):
                fixture = read(exporter.SOURCE)
                if error == "class":
                    fixture["data_class"] = "OBSERVED"
                elif error == "country":
                    fixture["values"].pop("USA")
                else:
                    fixture["values"]["USA"] = None
                source.write_text(json.dumps(fixture), encoding="utf-8")
                with patch.object(exporter, "SOURCE", source), self.assertRaises(ValueError):
                    exporter.export_for_ivm(out)
                self.assertFalse(out.exists())

    def test_epi_metadata_and_scores_match_the_snapshot(self):
        data = read(ROOT / "site/rating/rating-data.json")
        meta = read(ROOT / "site/rating/rating-meta.json")
        countries, registry = data["countries"], data["criteria_registry"]
        self.assertEqual(len({c["iso3"] for c in countries}), data["coverage"])
        self.assertEqual(data["coverage"], meta["countries"])
        self.assertEqual(data["wgi_weight_in_epi"], 0)
        self.assertEqual(meta["wgi_weight_in_epi"], 0)
        self.assertEqual(len(registry), meta["criteria_count"])
        self.assertEqual(len(meta["active_economic_criteria"]), data["criteria_active_count"])
        for status, key in [("ACTIVE", "active_economic_criteria"),
                            ("UNAVAILABLE", "unavailable_criteria"), ("PARTIAL", "partial_criteria")]:
            self.assertEqual(set(meta[key]), {k for k,v in registry.items() if v["status"] == status})
        weights = data["criteria_groups"]
        for key, item in registry.items():
            values = [c["criterion_values"][key] for c in countries if key in c["criterion_values"]]
            self.assertEqual(sorted({v["year"] for v in values}), item["years"])
            self.assertEqual(len(values), item["coverage"])
            self.assertEqual(item["group_weight"], weights[item["group"]])
        last = 101
        for rank, country in enumerate(sorted(countries, key=lambda c: c["economic_rank"]), 1):
            for lang in ("name_ru", "name_en"):
                self.assertTrue(country[lang])
                self.assertNotEqual(country[lang], country["iso3"])
            self.assertEqual(country["rank"], rank)
            self.assertLessEqual(country["economic_score"], last)
            last = country["economic_score"]
            groups = country["criteria_scores"]
            score = sum(weights[g] * s for g, s in groups.items()) / sum(weights[g] for g in groups)
            # The published group values have two decimals and EPI has one.
            self.assertAlmostEqual(score, last, delta=0.055)
