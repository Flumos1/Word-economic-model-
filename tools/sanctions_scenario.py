"""Sanctions shock scenario — second cross-model demonstrator.

Scenario: Major sanctions package targeting a country's defence
industrial base (DIB). 

Flow:
  IVM: military power erosion over time (DIB degradation)
  AMFE: economic consequences (trade, industrial output, FX)
  DREAM: market stress (defence sector, sovereign bonds, FX)

Status: RESEARCH_ONLY — scenario assumptions, not forecasts.
"""
import json
from datetime import datetime, timezone
from pathlib import Path

STATUS = "RESEARCH_ONLY"
ADMISSION = False
VERSION = "0.1.0"


def ivm_layer(country: str = "RUS") -> dict:
    """IVM military erosion layer.
    
    Sanctions degrade DIB → slower replenishment → weaker sustained power.
    """
    # IVM pilot scores (approximate)
    ivm_scores = {
        "RUS": 70.4, "CHN": 75.5, "IRN": 31.5, "PRK": 25.0
    }
    ivm = ivm_scores.get(country, 50.0)
    
    # Sanctions impact on military potential over time (SCENARIO)
    # Affects: industrial output (IND pillar), technology (TEC), logistics (LOG)
    affected_pillars = ["IND", "TEC", "LOG"]
    pillar_impact_pct = 0.15  # 15% degradation per affected pillar (SCENARIO)
    
    # Overall IVM degradation (SCENARIO — no independent calibration)
    ivm_degradation_1yr = ivm * len(affected_pillars) * pillar_impact_pct * 0.3
    ivm_degraded = ivm - ivm_degradation_1yr

    return {
        "schema": "ivm.sanctions_assessment.v1",
        "scenario_id": "SANCTIONS-DIB-1YR",
        "source_model": "IVM",
        "country": country,
        "status": STATUS,
        "assessment": {
            "ivm_baseline": round(ivm, 1),
            "ivm_after_1yr": round(ivm_degraded, 1),
            "degradation_pct": round(ivm_degradation_1yr / ivm * 100, 1),
            "affected_pillars": affected_pillars,
            "confidence": "LOW",  # SCENARIO
        },
        "sanctions_model": {
            "type": "dib_sanctions",
            "target_country": country,
            "duration_years": 1,
            "scope": "defence_industrial_base",
            "pillar_impact_pct": pillar_impact_pct,
        },
        "limitations": [
            "IVM degradation model is SCENARIO — no historical calibration",
            "Real sanctions impact depends on substitution capacity",
            "Domestic production capacity not modelled",
        ],
        "run_id": "ivm-sanctions-demo-001",
    }


def amfe_layer(ivm: dict) -> dict:
    """AMFE economic consequences layer."""
    country = ivm["sanctions_model"]["target_country"]
    degradation = ivm["assessment"]["degradation_pct"]
    
    # Economic impact of DIB sanctions
    # Historical analogues: Russia 2022, Iran ongoing
    gdp_impact_pct = -degradation * 0.2  # rough elasticity (SCENARIO)
    trade_volume_pct = -degradation * 0.5
    fx_depreciation_pct = degradation * 0.3
    defence_budget_impact_pct = -degradation * 0.4

    return {
        "schema": "amfe.sanctions_impact.v1",
        "scenario_id": "SANCTIONS-DIB-1YR",
        "source_model": "AMFE",
        "upstream_model": "IVM",
        "upstream_run_id": ivm["run_id"],
        "country": country,
        "status": STATUS,
        "admission": ADMISSION,
        "economic_impacts": {
            "gdp_impact_pct": {
                "value": round(gdp_impact_pct, 1),
                "range": [round(gdp_impact_pct * 1.5, 1), round(gdp_impact_pct * 0.5, 1)],
                "data_class": "SCENARIO",
            },
            "trade_volume_pct": {
                "value": round(trade_volume_pct, 1),
                "data_class": "SCENARIO",
            },
            "fx_depreciation_pct": {
                "value": round(fx_depreciation_pct, 1),
                "data_class": "SCENARIO",
            },
            "defence_budget_impact_pct": {
                "value": round(defence_budget_impact_pct, 1),
                "data_class": "SCENARIO",
            },
        },
        "limitations": [
            "All values are scenario assumptions",
            "No admitted AMFE model (admission=false)",
            "Elasticities from historical analogues (Russia 2022, Iran)",
        ],
        "run_id": "amfe-sanctions-demo-001",
    }


def dream_layer(amfe: dict) -> dict:
    """DREAM market stress layer."""
    fx_dep = amfe["economic_impacts"]["fx_depreciation_pct"]["value"]
    gdp_impact = amfe["economic_impacts"]["gdp_impact_pct"]["value"]

    return {
        "schema": "dream.sanctions_stress.v1",
        "scenario_id": "SANCTIONS-DIB-1YR",
        "source_model": "DREAM",
        "upstream_model": "AMFE",
        "upstream_run_id": amfe["run_id"],
        "status": STATUS,
        "admission": ADMISSION,
        "market_stress": {
            "defence_sector_equity_pct": round(gdp_impact * 2, 1),
            "sovereign_bond_spread_bps": round(abs(fx_dep) * 20, 0),
            "fx_spot_impact_pct": round(fx_dep, 1),
            "portfolio_drawdown_scenario_pct": round(gdp_impact * 0.5, 1),
        },
        "limitations": [
            "All market impacts are scenario assumptions",
            "DREAM not yet admitted (admission=false)",
            "No real factor model for sanctions stress",
        ],
        "run_id": "dream-sanctions-demo-001",
    }


def run_full_scenario(country: str = "RUS") -> dict:
    ivm = ivm_layer(country)
    amfe = amfe_layer(ivm)
    dream = dream_layer(amfe)

    return {
        "schema": "intermodel.scenario.v1",
        "scenario_id": "SANCTIONS-DIB-1YR",
        "scenario_name": f"Санкции против ОПК {country} — 1 год",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "status": STATUS,
        "admission": ADMISSION,
        "layers": {"ivm": ivm, "amfe": amfe, "dream": dream},
        "summary": {
            "military": f"ИВМ {ivm['assessment']['ivm_baseline']} → {ivm['assessment']['ivm_after_1yr']} (-{ivm['assessment']['degradation_pct']}%)",
            "economic": f"ВВП {amfe['economic_impacts']['gdp_impact_pct']['value']}%, торговля {amfe['economic_impacts']['trade_volume_pct']['value']}%",
            "market": f"ОПК акции {dream['market_stress']['defence_sector_equity_pct']}%, спред {dream['market_stress']['sovereign_bond_spread_bps']} bps",
        },
        "limitations": [
            "Все числа — сценарные допущения",
            "Ни одна модель не допущена во всех трёх проектах",
            "Нет исторической калибровки деградации ОПК",
        ],
    }


if __name__ == "__main__":
    import sys
    if sys.stdout.encoding and sys.stdout.encoding.lower() not in ('utf-8', 'utf8'):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    country = sys.argv[1] if len(sys.argv) > 1 else "RUS"
    result = run_full_scenario(country)

    out = Path("build/scenarios")
    out.mkdir(parents=True, exist_ok=True)
    path = out / f"sanctions_dib_{country}.json"
    path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"=== САНКЦИИ ОПК: {country} ===")
    s = result["summary"]
    print(f"Военный: {s['military']}")
    print(f"Экономика: {s['economic']}")
    print(f"Рынок: {s['market']}")
    print(f"Статус: {result['status']}")
    print(f"Файл: {path}")
