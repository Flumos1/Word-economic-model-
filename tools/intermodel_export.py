"""Inter-model export: AMFE scenario -> IVM/DREAM via INTERMODEL_EXPORT/1.0.0.

Builds provenance-carrying export records from the Hormuz US scenario
(``tools/hormuz_us_impact.py`` -> ``build/hormuz_us/report.json``): every record carries
schema/source_model/target_model/indicator/country/period/value/interval/unit/data_class/vintage/
available_at/upstream_run_id/sha256/status/admission. Fail-closed; RESEARCH_ONLY; no admit claims.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = "INTERMODEL_EXPORT/1.0.0"
DEFAULT_REPORT = ROOT / "build" / "hormuz_us" / "report.json"
DEFAULT_OUT = ROOT / "protocols" / "intermodel_export_hormuz.jsonl"
DATA_CLASSES = ("OBSERVED", "ESTIMATED", "IMPUTED", "INFERRED", "SCENARIO", "MODEL_OUTPUT")
STATUSES = ("RESEARCH_ONLY", "CANDIDATE", "SHADOW_TEST", "ADMITTED")
MODELS = ("AMFE", "IVM", "DREAM")
REQUIRED = ("schema", "export_id", "source_model", "target_model", "indicator_id",
            "country_iso3", "period", "value", "unit", "data_class", "vintage",
            "available_at", "upstream_run_id", "sha256", "status")


class ExportError(RuntimeError):
    """The scenario artefact is missing/broken or a record violates the schema."""


def load_report(path: Path) -> dict:
    path = Path(path)
    if not path.is_file():
        raise ExportError(f"scenario report not found: {path} (run tools/hormuz_us_impact.py first)")
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise ExportError(f"cannot read report {path}: {exc!r}") from exc


def _sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def build_records(report: dict, run_id: str, vintage: str, available_at: str) -> list[dict]:
    peak = report.get("peak") or {}
    stress = report.get("stress") or {}
    oil = report.get("oil_module") or {}
    monthly = report.get("monthly") or []
    social = report.get("social_political") or {}
    social_stress = stress.get("social_political") or {}
    sha = report.get("content_sha256") or _sha256_text(json.dumps(report, sort_keys=True, ensure_ascii=False))

    def rec(export_id, indicator_id, country, period, value, unit, data_class, interval=None,
            note=None):
        row = {
            "schema": SCHEMA, "export_id": export_id, "source_model": "AMFE",
            "target_model": "IVM", "indicator_id": indicator_id, "country_iso3": country,
            "period": period, "value": value, "unit": unit, "data_class": data_class,
            "vintage": vintage, "available_at": available_at, "upstream_run_id": run_id,
            "sha256": sha, "status": "RESEARCH_ONLY", "admission": False,
        }
        if interval is not None:
            row["interval"] = interval
        if note is not None:
            row["proxy_note"] = note
        return row

    prefix = f"amfe-ivm-hormuz6m-{run_id[:8]}"
    records = [
        rec(f"{prefix}-brent-peak", "brent_usd_bbl", "USA", "peak", peak.get("brent_usd_bbl"),
            "USD_bbl", "SCENARIO",
            {"low": oil.get("price_range_usd_bbl", {}).get("low"),
             "high": oil.get("price_range_usd_bbl", {}).get("high"), "level": 0.9}),
        rec(f"{prefix}-diesel-base", "diesel_usd_gal", "USA", "peak", peak.get("diesel_usd_gal"),
            "USD_gal", "SCENARIO",
            {"low": peak.get("diesel_usd_gal"), "high": stress.get("diesel_usd_gal"), "level": 0.9},
            "interval is base->stress band, not a confidence interval"),
        rec(f"{prefix}-diesel-stress", "diesel_usd_gal", "USA", "peak", stress.get("diesel_usd_gal"),
            "USD_gal", "SCENARIO",
            {"low": peak.get("diesel_usd_gal"), "high": stress.get("diesel_usd_gal"), "level": 0.9}),
        rec(f"{prefix}-gasoline-peak", "gasoline_usd_gal", "USA", "peak", peak.get("gasoline_usd_gal"),
            "USD_gal", "SCENARIO",
            {"low": (peak.get("gasoline_range_usd_gal") or {}).get("low"),
             "high": (peak.get("gasoline_range_usd_gal") or {}).get("high"), "level": 0.9}),
        rec(f"{prefix}-jet-stress", "jet_usd_gal", "USA", "peak", stress.get("jet_usd_gal"),
            "USD_gal", "SCENARIO", {"low": 2.5, "high": stress.get("jet_usd_gal"), "level": 0.9}),
        rec(f"{prefix}-cpi-base", "cpi_headline_pp", "USA", "peak", peak.get("cpi_headline_pp"),
            "pp", "SCENARIO",
            {"low": peak.get("cpi_headline_pp"), "high": stress.get("cpi_headline_pp"), "level": 0.9}),
        rec(f"{prefix}-cpi-stress", "cpi_headline_pp", "USA", "peak", stress.get("cpi_headline_pp"),
            "pp", "SCENARIO",
            {"low": peak.get("cpi_headline_pp"), "high": stress.get("cpi_headline_pp"), "level": 0.9}),
        rec(f"{prefix}-household-monthly", "household_monthly_cost_usd", "USA", "peak",
            peak.get("household_monthly_cost_usd"), "USD_month", "SCENARIO",
            {"low": monthly[-1].get("household_monthly_cost_usd") if monthly else None,
             "high": peak.get("household_monthly_cost_usd"), "level": 0.9}),
        rec(f"{prefix}-lowincome-shock", "low_income_budget_shock_pct", "USA", "peak",
            peak.get("low_income_budget_shock_pct"), "pct", "SCENARIO",
            {"low": peak.get("median_budget_shock_pct"), "high": peak.get("low_income_budget_shock_pct"),
             "level": 0.9}),
        rec(f"{prefix}-social", "social_risk_score_0_100", "USA", "peak",
            social.get("score_0_100"), "index_0_100", "MODEL_OUTPUT",
            {"low": social.get("score_0_100"), "high": social_stress.get("score_0_100"), "level": 0.9},
            "illustrative index on declared thresholds, not a probability of unrest"),
        rec(f"{prefix}-social-stress", "social_risk_score_0_100", "USA", "peak",
            social_stress.get("score_0_100"), "index_0_100", "MODEL_OUTPUT",
            {"low": social.get("score_0_100"), "high": social_stress.get("score_0_100"), "level": 0.9},
            "illustrative stress index, not a probability of unrest"),
    ]
    # monthly Brent path, scenario months M1..M6 (not calendar months)
    for i, m in enumerate(monthly, start=1):
        records.append(rec(f"{prefix}-brent-m{i}", "brent_usd_bbl", "USA", f"M{i}",
                           m.get("brent_usd_bbl"), "USD_bbl", "SCENARIO",
                           {"low": oil.get("price_range_usd_bbl", {}).get("low"),
                            "high": oil.get("price_range_usd_bbl", {}).get("high"), "level": 0.9},
                           "scenario month M%i, not a calendar month" % i))
    return records


def validate_record(rec: dict) -> None:
    for field in REQUIRED:
        if field not in rec or rec[field] in (None, ""):
            raise ExportError(f"record missing/empty field {field!r}: {rec.get('export_id')!r}")
    if rec["schema"] != SCHEMA:
        raise ExportError(f"bad schema {rec['schema']!r}")
    if rec["source_model"] not in MODELS or rec["target_model"] not in MODELS:
        raise ExportError("bad model enum")
    if rec["data_class"] not in DATA_CLASSES:
        raise ExportError(f"bad data_class {rec['data_class']!r}")
    if rec["status"] not in STATUSES or rec["status"] == "ADMITTED":
        raise ExportError("status must be non-ADMITTED (RESEARCH_ONLY/CANDIDATE/SHADOW_TEST)")
    if rec["admission"] is not False:
        raise ExportError("admission must be false")
    if rec["data_class"] != "OBSERVED" and "interval" not in rec:
        raise ExportError(f"interval required for data_class={rec['data_class']!r}")


def write_export(records: list[dict], path: Path) -> None:
    for rec in records:
        validate_record(rec)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n" for r in records),
                    encoding="utf-8", newline="\n")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Build the AMFE Hormuz inter-model export (INTERMODEL_EXPORT/1.0.0)")
    ap.add_argument("--report", default=str(DEFAULT_REPORT))
    ap.add_argument("--out", default=str(DEFAULT_OUT))
    ap.add_argument("--vintage", default=None, help="data cutoff YYYY-MM-DD (default today UTC)")
    ap.add_argument("--available-at", default=None)
    ap.add_argument("--run-id", default=None)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--check", action="store_true", help="validate the existing file and exit")
    args = ap.parse_args(argv)

    if args.check:
        path = Path(args.out)
        if not path.is_file():
            print(f"BLOCKED: {path} not found", file=sys.stderr)
            return 2
        lines = [json.loads(ln) for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip()]
        try:
            for rec in lines:
                validate_record(rec)
        except ExportError as exc:
            print(f"BLOCKED: {exc}", file=sys.stderr)
            return 2
        print(f"ok: {len(lines)} valid records")
        return 0

    report = load_report(Path(args.report))
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    vintage = args.vintage or now
    available_at = args.available_at or now
    run_id = args.run_id or f"hormuz_us-{report.get('content_sha256', '')[:8]}"
    records = build_records(report, run_id, vintage, available_at)
    write_export(records, Path(args.out))
    summary = {"ok": True, "records": len(records), "out": str(Path(args.out)),
               "run_id": run_id, "status": "RESEARCH_ONLY", "admission": False}
    print(json.dumps(summary, ensure_ascii=False) if args.json else
          f"ok: {summary['records']} records -> {summary['out']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
