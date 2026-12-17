"""Export an explicitly synthetic GDP scenario for offline IVM contract tests."""
import hashlib
import json
import math
import uuid
from datetime import datetime, timezone
from pathlib import Path

SCHEMA = "INTERMODEL_EXPORT/1.0.0"
SOURCE_MODEL = "AMFE"
TARGET_MODEL = "IVM"
STATUS = "RESEARCH_ONLY"
ADMISSION = False

# IVM pilot countries (40)
IVM_PILOT_ISO3 = [
    "USA", "CHN", "RUS", "GBR", "FRA", "DEU", "JPN", "IND", "BRA", "KOR",
    "ISR", "IRN", "TUR", "SAU", "PAK", "UKR", "POL", "TWN", "NGA", "EGY",
    "ARG", "MEX", "VNM", "THA", "IDN", "MYS", "PHL", "BGD", "ETH", "COD",
    "SDN", "PRK", "MMR", "SYR", "YEM", "LBN", "IRQ", "AFG", "SOM", "ERI"
]

SOURCE = Path(__file__).resolve().parents[1] / "protocols" / "ivm_gdp_demo.json"


def export_for_ivm(output_path: str = "build/ivm_export/demo/gdp_scenario.jsonl") -> int:
    """Write the 40-country fixture and its provenance, never an observed series."""
    out = Path(output_path)
    raw = SOURCE.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    demo = json.loads(raw)
    values = demo["values"]
    if (demo["data_class"] != "SCENARIO" or demo["indicator_id"] != "gdp_usd_bn"
            or demo["unit"] != "USD_bn" or set(values) != set(IVM_PILOT_ISO3)):
        raise ValueError("Unexpected demo class, indicator, unit or country coverage")
    now = datetime.now(timezone.utc)
    run_id = f"amfe-demo-{uuid.uuid4().hex}"
    records = []
    for iso3 in IVM_PILOT_ISO3:
        value = values[iso3]
        if type(value) not in (float, int) or not math.isfinite(value) or value <= 0:
            raise ValueError(f"Invalid demo GDP for {iso3}")
        records.append({
            "schema": SCHEMA, "export_id": f"{run_id}-{iso3}",
            "source_model": SOURCE_MODEL, "target_model": TARGET_MODEL,
            "indicator_id": demo["indicator_id"], "country_iso3": iso3,
            "period": demo["period"], "unit": demo["unit"], "value": value,
            "data_class": "SCENARIO", "vintage": demo["vintage"],
            "available_at": demo["vintage"], "upstream_run_id": run_id,
            "sha256": digest, "status": STATUS, "admission": ADMISSION,
            "source_note": demo["note"],
            "interval": {"low": value * 0.97, "high": value * 1.03, "level": 0.9},
        })
    payload = "".join(json.dumps(r, ensure_ascii=False, allow_nan=False) + "\n"
                      for r in records).encode("utf-8")
    manifest = {
        "schema": "amfe.ivm_export_manifest.v1",
        "run_id": run_id, "generated_at": now.isoformat(),
        "source_file": "protocols/ivm_gdp_demo.json", "source_sha256": digest,
        "target_model": TARGET_MODEL, "n_records": len(records), "countries": len(values),
        "status": STATUS, "admission": ADMISSION, "data_class": "SCENARIO",
        "note": demo["note"], "output_file": str(out),
        "output_sha256": hashlib.sha256(payload).hexdigest(),
    }
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(payload)
    out.with_name("manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return len(records)


if __name__ == "__main__":
    print(f"SCENARIO / RESEARCH_ONLY — {export_for_ivm()} demo records")
