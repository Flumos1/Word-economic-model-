"""Ormuz Strait blockade scenario — first cross-model demonstrator.

Flow:
  IVM military assessment -> AMFE economic impact -> DREAM market stress

This is a SCENARIO demonstrator, not a forecast.
All values are scenario assumptions with stated ranges.
Status: RESEARCH_ONLY
"""
import json
from datetime import datetime, timezone
from pathlib import Path

STATUS = "RESEARCH_ONLY"
ADMISSION = False
VERSION = "0.1.0"


def ivm_layer() -> dict:
    """IVM military assessment layer.
    
    Based on IVM pilot data for Iran vs USA+SAU coalition.
    Source: IVM API v1 (prototype/api/v1)
    """
    return {
        "schema": "ivm.theatre_assessment.v1",
        "scenario_id": "ORMUZ-BLOCKADE-45D",
        "source_model": "IVM",
        "status": STATUS,
        "assessment": {
            "iran_ivm_score": 31.5,          # from IVM expert set
            "coalition_ivm_score": 92.0,      # USA + SAU approximate
            "power_ratio_A_B": 0.34,          # Iran vs Coalition
            "blockade_capability": "PARTIAL", # Iran can harass, not full blockade
            "duration_scenario_days": 45,
            "confidence": "LOW",              # SCENARIO assumption
        },
        "military_scenario": {
            "type": "strait_access_restriction",
            "strait": "Hormuz",
            "restriction_level_pct": 0.35,    # 35% capacity reduction (SCENARIO)
            "restriction_range": [0.20, 0.55], # uncertainty range
            "duration_days": 45,
            "duration_range": [15, 90],
        },
        "limitations": [
            "IVM measures potential, not actual naval capability",
            "Blockade capability is scenario assumption, not model output",
            "No real-time military intelligence",
        ],
        "vintage": "2025",
        "run_id": "ivm-ormuz-demo-001",
    }


def amfe_layer(ivm: dict) -> dict:
    """AMFE economic impact layer.
    
    Takes IVM military scenario as input, computes economic consequences.
    Uses AMFE geopolitical scenario module.
    """
    restriction = ivm["military_scenario"]["restriction_level_pct"]
    duration = ivm["military_scenario"]["duration_days"]
    
    # Ormuz carries ~20% of world oil trade
    ormuz_oil_share = 0.20
    
    # Oil price shock (SCENARIO — based on historical analogues)
    oil_shock_pct = restriction * ormuz_oil_share * 150  # rough elasticity
    oil_price_base = 78.0  # USD/bbl baseline
    oil_price_stressed = oil_price_base * (1 + oil_shock_pct / 100)
    
    # Freight rates
    freight_multiplier = 1 + restriction * 2.5  # SCENARIO
    
    # Trade impact (MRIO-based estimate — RESEARCH_ONLY)
    trade_volume_impact_pct = -restriction * ormuz_oil_share * 0.5
    
    return {
        "schema": "amfe.geopol_impact.v1",
        "scenario_id": "ORMUZ-BLOCKADE-45D",
        "source_model": "AMFE",
        "upstream_model": "IVM",
        "upstream_run_id": ivm["run_id"],
        "status": STATUS,
        "admission": ADMISSION,
        "inputs_from_ivm": {
            "restriction_level_pct": restriction,
            "duration_days": duration,
        },
        "economic_impacts": {
            "oil_price_bbl": {
                "baseline": oil_price_base,
                "stressed": round(oil_price_stressed, 1),
                "shock_pct": round(oil_shock_pct, 1),
                "range": [round(oil_price_stressed * 0.8, 1), round(oil_price_stressed * 1.3, 1)],
                "unit": "USD_per_bbl",
                "data_class": "SCENARIO",
            },
            "freight_rate_multiplier": {
                "value": round(freight_multiplier, 2),
                "range": [round(freight_multiplier * 0.7, 2), round(freight_multiplier * 1.5, 2)],
                "data_class": "SCENARIO",
            },
            "world_trade_volume_impact_pct": {
                "value": round(trade_volume_impact_pct, 2),
                "range": [round(trade_volume_impact_pct * 1.5, 2), round(trade_volume_impact_pct * 0.5, 2)],
                "data_class": "SCENARIO",
            },
            "duration_days": duration,
        },
        "limitations": [
            "All values are scenario assumptions, not AMFE admitted model outputs",
            "MRIO impact is rough estimate, not full MRIO computation",
            "No admitted macroeconomic model (admission=false)",
            "Oil elasticity based on historical analogues (Gulf War, 2019 drone strikes)",
        ],
        "run_id": "amfe-ormuz-demo-001",
    }


def dream_layer(amfe: dict) -> dict:
    """DREAM market stress layer.
    
    Takes AMFE economic scenario as input, computes market stress indicators.
    """
    oil_shock = amfe["economic_impacts"]["oil_price_bbl"]["shock_pct"]
    freight_mult = amfe["economic_impacts"]["freight_rate_multiplier"]["value"]
    
    # Energy sector equity impact (SCENARIO)
    energy_equity_pct = oil_shock * 0.4  # partial pass-through
    
    # Volatility spike (SCENARIO — based on VIX behaviour in oil shocks)
    vol_spike_multiplier = 1 + abs(oil_shock) / 50
    
    # Portfolio impact for energy-exposed portfolio (SCENARIO)
    portfolio_drawdown_scenario = -abs(oil_shock) * 0.15
    
    return {
        "schema": "dream.market_stress.v1",
        "scenario_id": "ORMUZ-BLOCKADE-45D",
        "source_model": "DREAM",
        "upstream_model": "AMFE",
        "upstream_run_id": amfe["run_id"],
        "status": STATUS,
        "admission": ADMISSION,
        "market_stress": {
            "oil_brent_shock_pct": oil_shock,
            "energy_equity_impact_pct": round(energy_equity_pct, 1),
            "freight_rate_multiplier": freight_mult,
            "vol_spike_multiplier": round(vol_spike_multiplier, 2),
            "portfolio_drawdown_scenario_pct": round(portfolio_drawdown_scenario, 1),
        },
        "limitations": [
            "All market impacts are scenario assumptions, not DREAM admitted model outputs",
            "No real factor model yet (Stage 2 synthetic only)",
            "Market elasticities from historical analogues",
            "DREAM not yet admitted — admission=false",
        ],
        "run_id": "dream-ormuz-demo-001",
    }


def run_full_scenario() -> dict:
    ivm = ivm_layer()
    amfe = amfe_layer(ivm)
    dream = dream_layer(amfe)
    
    return {
        "schema": "intermodel.scenario.v1",
        "scenario_id": "ORMUZ-BLOCKADE-45D",
        "scenario_name": "Блокировка Ормузского пролива на 45 дней",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "status": STATUS,
        "admission": ADMISSION,
        "layers": {
            "ivm": ivm,
            "amfe": amfe,
            "dream": dream,
        },
        "summary": {
            "military": f"Иран: частичное ограничение доступа ({ivm['military_scenario']['restriction_level_pct']*100:.0f}%)",
            "economic": f"Нефть +{amfe['economic_impacts']['oil_price_bbl']['shock_pct']:.1f}%, фрахт ×{amfe['economic_impacts']['freight_rate_multiplier']['value']:.1f}",
            "market": f"Волатильность ×{dream['market_stress']['vol_spike_multiplier']:.1f}, портфель {dream['market_stress']['portfolio_drawdown_scenario_pct']:.1f}%",
        },
        "limitations": [
            "Все числа — сценарные допущения",
            "Ни одна из трёх моделей не допущена (admission=false во всех трёх проектах)",
            "Нет круговой зависимости: IVM → AMFE → DREAM (однонаправленно)",
            "Лаг между слоями: каждый слой берёт вывод предыдущего за T-1",
        ],
    }


if __name__ == "__main__":
    import sys
    if sys.stdout.encoding and sys.stdout.encoding.lower() not in ('utf-8', 'utf8'):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    result = run_full_scenario()
    out = Path("build/scenarios")
    out.mkdir(parents=True, exist_ok=True)
    path = out / "ormuz_blockade_45d.json"
    path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    
    print("=== СЦЕНАРИЙ: Блокировка Ормуза ===")
    s = result["summary"]
    print(f"Военный слой: {s['military']}")
    print(f"Экономический: {s['economic']}")
    print(f"Рыночный: {s['market']}")
    print(f"\nСтатус: {result['status']} | Допуск: {result['admission']}")
    print(f"Файл: {path}")
