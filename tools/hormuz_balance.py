"""Условный шок Brent в первые 45 суток. Не изменяет реестр и входные данные."""
import argparse
import csv
import hashlib
import json
import math
from datetime import date
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from amfe.markets.oil import DEFAULT_PARAMS, OilModule, DAYS_PER_MONTH


def price_snapshot():
    path = ROOT / "data/public/eia_brent_daily.csv"
    meta = json.loads(path.with_suffix(".meta.json").read_text(encoding="utf-8"))
    digest = hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    if digest != meta["file_sha256"] or meta["dataset_id"] != "eia_brent_daily":
        raise ValueError("Снимок Brent не соответствует паспорту")
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = [(date.fromisoformat(r["date"]), float(r["value"])) for r in csv.DictReader(stream)]
    if (len(rows) != meta["observations"] or not rows
            or any(not math.isfinite(v) or v <= 0 for _, v in rows)
            or any(b[0] <= a[0] for a, b in zip(rows, rows[1:]))
            or rows[-1][0].isoformat() != meta["raw_source"]["latest_data"]
            or rows[-1][0] > date.fromisoformat(meta["retrieved_at"])):
        raise ValueError("Нарушена хронология, цена или полнота Brent")
    return dict(sha256=digest, observations=len(rows), date=rows[-1][0].isoformat(),
                spot=rows[-1][1], source=meta["source_url"], retrieved=meta["retrieved_at"])


def balance(share, snapshot, premium=DEFAULT_PARAMS["risk_premium"]):
    if not 0 < share <= 1 or not math.isfinite(premium) or premium < 0:
        raise ValueError("Для стресса нужна доля от 0 (исключая) до 1 и неотрицательная премия")
    # Полный горизонт движка сохраняет темп адаптации. После 45-го дня значения не используются.
    base = snapshot["spot"]
    result = OilModule().run("hormuz_closed_3m", closure_share=share,
                             closure_months=2, base_price=base, risk_premium=premium)
    if result.units != "USD/bbl" or not all(result.checks.values()):
        raise ValueError(f"Не прошли проверки нефтяной модели: {result.checks}")
    prices = list(result.price_path[:2])
    weighted = (prices[0]*DAYS_PER_MONTH + prices[1]*(45-DAYS_PER_MONTH))/45
    return dict(schema="amfe.hormuz_balance.v1", status="RESEARCH_ONLY", admission=False,
                module=result.module_id, days=45, share=share, premium_usd=premium,
                flow_loss_mbd=round(share * DEFAULT_PARAMS["hormuz_transit"], 6),
                base=base, monthly_usd=prices, mean_usd=round(weighted, 6),
                oil_shock_pct=round(100*(weighted/base-1), 6), checks=result.checks)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--share", type=float, nargs="+", default=[0.20, 0.35, 0.55])
    args = ap.parse_args()
    snap = price_snapshot()
    print(json.dumps({"snapshot": snap, "cases": [balance(x, snap) for x in args.share],
                      "no_premium": [balance(x, snap, 0) for x in args.share]},
                     ensure_ascii=False, allow_nan=False, indent=2))
