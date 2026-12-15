"""Fail-closed validator for the cross-project KAGGLE_* registry."""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "protocols" / "kaggle_registry.json"
SLUG = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
REQUIRED = {
    "KAGGLE_DATASET_ID", "KAGGLE_OWNER_SLUG", "KAGGLE_DATASET_VERSION",
    "KAGGLE_DATASET_URL", "KAGGLE_TITLE", "KAGGLE_ORIGINAL_PUBLISHER",
    "KAGGLE_UPSTREAM_URL", "KAGGLE_DATASET_LICENSE", "KAGGLE_LICENSE_STATUS",
    "KAGGLE_RETRIEVED_AT", "KAGGLE_SHA256", "KAGGLE_OBSERVATION_PERIOD",
    "KAGGLE_AVAILABLE_AT", "KAGGLE_VINTAGE", "KAGGLE_PIT_USABLE",
    "KAGGLE_SCHEMA_STATUS", "KAGGLE_LINEAGE_STATUS", "KAGGLE_PROJECTS",
    "KAGGLE_ALLOWED_ROLE", "KAGGLE_STATUS", "KAGGLE_NOTES",
}


def validate(path: Path = REGISTRY) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    assert data["schema"] == "AMFE-KAGGLE-REGISTRY/1.0.0"
    assert data["status"] == "RESEARCH_ONLY" and data["admission"] is False
    definitions = data["field_definitions"]
    assert REQUIRED <= set(definitions)
    allowed = data["allowed_values"]
    for key in ("KAGGLE_LICENSE_STATUS", "KAGGLE_SCHEMA_STATUS", "KAGGLE_LINEAGE_STATUS",
                "KAGGLE_ALLOWED_ROLE", "KAGGLE_STATUS"):
        assert key in allowed and allowed[key]
    ids = []
    for row in data["records"]:
        assert set(REQUIRED) <= set(row), f"record misses fields: {row.get('KAGGLE_DATASET_ID')}"
        assert SLUG.fullmatch(row["KAGGLE_DATASET_ID"])
        assert row["KAGGLE_DATASET_URL"].startswith("https://www.kaggle.com/")
        assert row["KAGGLE_LICENSE_STATUS"] in allowed["KAGGLE_LICENSE_STATUS"]
        assert row["KAGGLE_SCHEMA_STATUS"] in allowed["KAGGLE_SCHEMA_STATUS"]
        assert row["KAGGLE_LINEAGE_STATUS"] in allowed["KAGGLE_LINEAGE_STATUS"]
        assert row["KAGGLE_ALLOWED_ROLE"] in allowed["KAGGLE_ALLOWED_ROLE"]
        assert row["KAGGLE_STATUS"] in allowed["KAGGLE_STATUS"]
        if row["KAGGLE_PIT_USABLE"]:
            assert row["KAGGLE_AVAILABLE_AT"] and row["KAGGLE_VINTAGE"] != "UNKNOWN"
            assert row["KAGGLE_SHA256"] and row["KAGGLE_LINEAGE_STATUS"] == "TRACEABLE"
        ids.append(row["KAGGLE_DATASET_ID"])
    assert ids == sorted(set(ids))
    return {"valid": True, "records": len(ids), "fields": len(REQUIRED)}


if __name__ == "__main__":
    print(json.dumps(validate(), ensure_ascii=False))
