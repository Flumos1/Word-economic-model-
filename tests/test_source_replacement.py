"""Source replacement / citation policy: the 7 non-VERIFIED sources are never citable."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

NON_CITABLE = {
    "FAO_FAOSTAT", "OPEC", "USDA_FAS_EXPORT_SALES",
    "IEA", "ICE_NYMEX_SETTLEMENTS", "KPLER", "VORTEXA",
}


class SourceReplacementPolicy(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        registry = json.loads((ROOT / "protocols" / "source_registry.json").read_text(encoding="utf-8"))
        cls.registry = registry
        cls.by_id = {s["source_id"]: s for s in registry["sources"]}

    def test_seven_non_verified_are_not_citable(self):
        for sid in NON_CITABLE:
            self.assertIn(sid, self.by_id, sid)
            self.assertFalse(self.by_id[sid].get("citable", True), sid)
            self.assertIn("replaced_by", self.by_id[sid], sid)

    def test_verified_requires_retrieved_at(self):
        for s in self.registry["sources"]:
            if s["status"] == "VERIFIED":
                self.assertIsNotNone(s.get("retrieved_at"), s["source_id"])
                self.assertTrue(s.get("citable", True), s["source_id"])

    def test_replacement_ids_exist(self):
        for sid in NON_CITABLE:
            for target in self.by_id[sid].get("replaced_by", []):
                self.assertIn(target, self.by_id, f"{sid} -> {target}")

    def test_verified_count(self):
        verified = [s for s in self.registry["sources"] if s["status"] == "VERIFIED"]
        self.assertGreaterEqual(len(verified), 10)


if __name__ == "__main__":
    unittest.main()
