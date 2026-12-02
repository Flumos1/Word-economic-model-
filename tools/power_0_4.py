#!/usr/bin/env python3
"""P2 power-gate for preregistration 0.4 (docs/250 P2; docs/262).

Reproducible power calculations for the *planned* 0.4 primary test: a paired comparison of two
forecast loss series (candidate vs control/anchored comparator) on PIT origins, one-sided
alternative "candidate is better", alpha = 0.05, power = 0.80, plus a Romano-Wolf-style family
multiplicity adjustment (conservative Bonferroni-equivalent per-test level alpha/m).

Model
-----
For a paired loss differential d_i = L_candidate,i - L_comparator,i:

    n* = ceil( ((z_{1-alpha/m} + z_{power}) * CV_d / Delta)^2 ),

where Delta = mean(d)/L_comparator is the *relative loss improvement* and CV_d = sd(d)/L_comparator
is the coefficient of variation of the per-origin loss differential.  For an RMSE-relative
improvement r, the squared-error loss ratio is (1-r)^2, so Delta = 1 - (1-r)^2 = 2r - r^2.

The only *measured* paired-loss experiment in the repo is docs/95 (SPF member on/off, T2 h=0,
n=91 REAL_TIME paired origins): the published relative loss and the one-sided DM p-value imply
z = Phi^-1(1-p), Cohen's d_z = z/sqrt(n), and therefore CV_d = (1 - relative loss)/d_z.
Those measured CV_d values (RMSE 0.41, CRPS 0.31 on W1+W2) are the central assumption; the table
also shows CV_d = 0.25 and 0.60 as sensitivity.  This is an assumption, not a new estimate: a
different comparator pair will have a different CV_d and the code re-computes n* for any input.

Available outcome counts are fixed constants with sources (docs/170, docs/174, docs/254, docs/95).
No raw forecasts/actuals are read or written; the tool prints aggregates only.  It does not write
protocols and does not activate anything.

Usage:
    python tools/power_0_4.py            # human-readable tables
    python tools/power_0_4.py --json     # machine-readable dict (no raw values)
"""
from __future__ import annotations

import argparse
import json
import math

try:  # scipy is available in the environment; keep a deterministic fallback otherwise
    from scipy.stats import norm as _scipy_norm

    def _norm_ppf(p: float) -> float:
        return float(_scipy_norm.ppf(p))
    _BACKEND = "scipy.stats.norm"
except Exception:  # pragma: no cover - exercised only when scipy is absent
    _BACKEND = "acklam-rational-approx"

    def _norm_ppf(p: float) -> float:  # Acklam's rational approximation
        if not 0.0 < p < 1.0:
            raise ValueError("p must be in (0, 1)")
        a = (-3.969683028665376e01, 2.209460984245205e02, -2.759285104469687e02,
             1.383577518672690e02, -3.066479806614716e01, 2.506628277459239e00)
        b = (-5.447609879822406e01, 1.615858368580409e02, -1.556989798598866e02,
             6.680131188771972e01, -1.328068155288572e01)
        c = (-7.784894002430293e-03, -3.223964580411365e-01, -2.400758277161838e00,
             -2.549732539343734e00, 4.374664141464968e00, 2.938163982698783e00)
        d = (7.784695709041462e-03, 3.224671290700398e-01, 2.445134137142996e00,
             3.754408661907416e00)
        low, high = 0.02425, 1.0 - 0.02425
        if p < low:
            q = math.sqrt(-2.0 * math.log(p))
            return (((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / \
                   ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1.0)
        if p > high:
            q = math.sqrt(-2.0 * math.log(1.0 - p))
            return -(((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / \
                    ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1.0)
        q = p - 0.5
        r = q * q
        return (((((a[0] * r + a[1]) * r + a[2]) * r + a[3]) * r + a[4]) * r + a[5]) * q / \
               (((((b[0] * r + b[1]) * r + b[2]) * r + b[3]) * r + b[4]) * r + 1.0)


ALPHA = 0.05
POWER = 0.80
DEFAULT_CV = 0.40          # measured docs/95 W1+W2 RMSE paired CV_d ~0.41 (rounded down)
CV_SENSITIVITY = (0.25, 0.40, 0.60)
RMSE_EFFECTS = (0.05, 0.075, 0.10, 0.15)         # relative RMSE improvement r
FAMILY_SIZES = (1, 2, 4)                         # primary test only / {RMSE,CRPS} / +slices

#: Measured paired experiment (docs/95 §3.1): SPF member on/off, T2 h=0, REAL_TIME.
#: ``relative_loss`` is the published relative loss (RMSE relative is squared to loss ratio;
#: CRPS relative is already a loss ratio).  ``dm_p`` is the one-sided DM p-value.
MEASURED_PAIRED = {
    "T2 h=0 W1+W2 RMSE": {"n": 91, "relative": 0.9554, "relative_is_rmse": True,
                          "dm_p": 0.0207, "source": "docs/95 §3.1"},
    "T2 h=0 W1+W2 CRPS": {"n": 91, "relative": 0.9114, "relative_is_rmse": False,
                          "dm_p": 0.0036, "source": "docs/95 §3.1"},
    "T2 h=0 W1 RMSE": {"n": 40, "relative": 0.9784, "relative_is_rmse": True,
                       "dm_p": 0.0133, "source": "docs/95 §3.1"},
    "T2 h=0 W2 RMSE": {"n": 51, "relative": 0.9427, "relative_is_rmse": True,
                       "dm_p": 0.0437, "source": "docs/95 §3.1"},
}

#: PIT outcome counts available for a 0.4-style paired test, with sources (no new data implied).
AVAILABLE_OUTCOMES = {
    "C4 W1_EXT recession origins": {"n": 16, "note": "121 REAL_TIME + 83 reconstructed; 8 REAL_TIME-only",
                                    "source": "docs/170 §2"},
    "C4 W1_EXT REAL_TIME-only recession origins": {"n": 8, "note": "INCONCLUSIVE slice (<12)",
                                                   "source": "docs/170 §2/§3"},
    "C4 W2 recession origins": {"n": 18, "note": "REAL_TIME W2 2007-2019", "source": "docs/170 §2"},
    "SPF T2 h=0 calendar-scored": {"n": 117, "note": "W1 66 / W2 51; eligible 360",
                                   "source": "docs/174 §5"},
    "SPF T2 h=0 paired with the ensemble": {"n": 91, "note": "W1 40 / W2 51 paired REAL_TIME origins",
                                            "source": "docs/95 §2/§3.1"},
    "SPF T2 h=1 calendar-scored": {"n": 116, "note": "W1 65 / W2 51; usable as ensemble member: 0 "
                                     "(frozen spf_alignment, docs/95 §4)", "source": "docs/174 §5"},
    "Livingston T2 h=0 strict": {"n": 32, "note": "W1 6 / W2 26; post-2004 strict",
                                 "source": "docs/174 §5; docs/254 §4.2"},
    "Livingston T2 h=0 broad": {"n": 55, "note": "W1 29 / W2 26; pre-2004 base-value caveat",
                                "source": "docs/254 §4.2"},
    "NY Fed Staff Nowcast T2 h=0": {"n": 48, "note": "W2 only 2016-2019; W1 0",
                                    "source": "docs/174 §5"},
}


class PowerError(ValueError):
    """Invalid power-gate input."""


def _check_alpha(alpha: float) -> float:
    alpha = float(alpha)
    if not 0.0 < alpha < 0.5:
        raise PowerError("alpha must be in (0, 0.5)")
    return alpha


def _check_power(power: float) -> float:
    power = float(power)
    if not 0.5 < power < 1.0:
        raise PowerError("power must be in (0.5, 1)")
    return power


def loss_improvement_from_rmse(relative_rmse: float) -> float:
    """Relative squared-error loss improvement for an RMSE-relative improvement (1-r)^2."""
    relative_rmse = float(relative_rmse)
    if not 0.0 < relative_rmse <= 1.0:
        raise PowerError("relative RMSE must be in (0, 1]")
    return 1.0 - relative_rmse ** 2


def rmse_improvement_from_loss(loss_improvement: float) -> float:
    loss_improvement = float(loss_improvement)
    if not 0.0 <= loss_improvement < 1.0:
        raise PowerError("loss improvement must be in [0, 1)")
    return 1.0 - math.sqrt(1.0 - loss_improvement)


def standardized_effect(loss_improvement: float, cv_d: float = DEFAULT_CV) -> float:
    """Cohen's d_z of the paired loss differential: Delta / CV_d."""
    cv_d = float(cv_d)
    if not 0.0 < cv_d:
        raise PowerError("cv_d must be positive")
    return float(loss_improvement) / cv_d


def required_n(effect_dz: float, alpha: float = ALPHA, power: float = POWER,
               family: int = 1) -> int:
    """Required number of independent paired origins (ceil)."""
    alpha, power = _check_alpha(alpha), _check_power(power)
    family = int(family)
    if family < 1:
        raise PowerError("family must be a positive integer")
    effect_dz = float(effect_dz)
    if not math.isfinite(effect_dz) or effect_dz <= 0.0:
        raise PowerError("standardized effect must be positive")
    z = _norm_ppf(1.0 - alpha / family) + _norm_ppf(power)
    return int(math.ceil((z / effect_dz) ** 2))


def required_n_for_rmse(relative_rmse: float, *, cv_d: float = DEFAULT_CV,
                        alpha: float = ALPHA, power: float = POWER, family: int = 1) -> int:
    return required_n(standardized_effect(loss_improvement_from_rmse(relative_rmse), cv_d),
                      alpha=alpha, power=power, family=family)


def detectable_rmse(n: int, *, cv_d: float = DEFAULT_CV, alpha: float = ALPHA,
                    power: float = POWER, family: int = 1) -> float:
    """Smallest RMSE-relative improvement detectable with n paired origins."""
    n = int(n)
    if n < 2:
        raise PowerError("n must be at least 2")
    alpha, power = _check_alpha(alpha), _check_power(power)
    cv_d = float(cv_d)
    if cv_d <= 0.0:
        raise PowerError("cv_d must be positive")
    z = _norm_ppf(1.0 - alpha / int(family)) + _norm_ppf(power)
    loss_improvement = z * cv_d / math.sqrt(n)
    if loss_improvement >= 1.0:
        return 1.0
    return rmse_improvement_from_loss(loss_improvement)


def cv_d_from_measured(n: int, relative_loss: float, dm_p: float, *,
                       relative_is_rmse: bool = False) -> float:
    """Back out CV_d from a published paired experiment (docs/95): Delta / d_z."""
    n = int(n)
    if n < 3:
        raise PowerError("n must be at least 3")
    dm_p = float(dm_p)
    if not 0.0 < dm_p < 0.5:
        raise PowerError("one-sided DM p must be in (0, 0.5)")
    loss_relative = float(relative_loss) ** 2 if relative_is_rmse else float(relative_loss)
    improvement = 1.0 - loss_relative
    if improvement <= 0.0:
        raise PowerError("the published relative loss must be below 1 (candidate better)")
    z = _norm_ppf(1.0 - dm_p)
    d_z = z / math.sqrt(n)
    return improvement / d_z


def measured_cv_table() -> dict:
    return {
        name: {
            "n": row["n"],
            "relative_loss": (row["relative"] ** 2 if row["relative_is_rmse"]
                              else row["relative"]),
            "dm_p_one_sided": row["dm_p"],
            "cv_d": round(cv_d_from_measured(row["n"], row["relative"], row["dm_p"],
                                             relative_is_rmse=row["relative_is_rmse"]), 4),
            "source": row["source"],
        }
        for name, row in MEASURED_PAIRED.items()
    }


def required_n_table(effects=RMSE_EFFECTS, cvs=CV_SENSITIVITY, families=(1, 4),
                     alpha: float = ALPHA, power: float = POWER) -> list:
    rows = []
    for cv_d in cvs:
        for rmse_effect in effects:
            for family in families:
                rows.append({
                    "cv_d": float(cv_d),
                    "rmse_improvement": float(rmse_effect),
                    "loss_improvement": round(loss_improvement_from_rmse(1.0 - rmse_effect), 6),
                    "family": int(family),
                    "required_n": required_n_for_rmse(1.0 - rmse_effect, cv_d=cv_d,
                                                      alpha=alpha, power=power, family=family),
                })
    return rows


def available_outcomes_table(cv_d: float = DEFAULT_CV, alpha: float = ALPHA,
                             power: float = POWER, family: int = 1) -> list:
    rows = []
    for name, info in AVAILABLE_OUTCOMES.items():
        rows.append({
            "source": name,
            "available_n": info["n"],
            "detectable_rmse_improvement": round(detectable_rmse(
                info["n"], cv_d=cv_d, alpha=alpha, power=power, family=family), 4),
            "note": info["note"],
            "source_docs": info["source"],
        })
    return rows


def build_report(cv_d: float = DEFAULT_CV, alpha: float = ALPHA, power: float = POWER) -> dict:
    report = {
        "schema": "amfe.power_0_4.v1",
        "purpose": ("P2 power gate for preregistration 0.4: required number of independent paired "
                    "PIT origins for a planned effect, compared with the available outcomes"),
        "parameters": {"alpha_one_sided": alpha, "power": power, "cv_d_central": cv_d,
                       "cv_d_sensitivity": list(CV_SENSITIVITY),
                       "norm_backend": _BACKEND},
        "formula": ("n* = ceil(((z_{1-alpha/m} + z_{power}) * CV_d / Delta)^2); "
                    "Delta = 1 - (1-r)^2 for RMSE improvement r; CV_d = sd(loss differential)/mean loss"),
        "measured_cv_d": measured_cv_table(),
        "required_n": required_n_table(alpha=alpha, power=power),
        "available_outcomes": available_outcomes_table(cv_d=cv_d, alpha=alpha, power=power),
        "verdict": _verdict(cv_d=cv_d, alpha=alpha, power=power),
        "limitations": [
            "CV_d is an assumption measured on one paired experiment (docs/95, SPF member on/off, "
            "T2 h=0, n=91); a different comparator pair can have a different CV_d",
            "the normal approximation for the two-sided/bootstrap DM test is standard but ignores "
            "the HLN/t(n-1) small-sample correction; for n>=40 the effect is small",
            "Bonferroni-equivalent family adjustment alpha/m is conservative vs the Romano-Wolf "
            "stepdown; the table therefore errs on the safe side",
            "available outcome counts are PIT calendar counts; paired subsets are smaller and are "
            "named separately where they exist",
            "this is a design calculation, not an evaluation: no forecast or actual values are read",
        ],
    }
    return report


def _verdict(cv_d: float, alpha: float, power: float) -> dict:
    """Honest verdict for the two candidate 0.4 designs (C4-gated vs T2 external-anchored)."""
    detectable_c4 = detectable_rmse(16, cv_d=cv_d, alpha=alpha, power=power)
    detectable_c4_rt = detectable_rmse(8, cv_d=cv_d, alpha=alpha, power=power)
    detectable_spf = detectable_rmse(91, cv_d=cv_d, alpha=alpha, power=power)
    detectable_n = {
        "required_n_for_5pct_rmse": required_n_for_rmse(0.95, cv_d=cv_d,
                                                        alpha=alpha, power=power),
        "required_n_for_7_5pct_rmse": required_n_for_rmse(0.925, cv_d=cv_d,
                                                          alpha=alpha, power=power),
        "required_n_for_10pct_rmse": required_n_for_rmse(0.90, cv_d=cv_d,
                                                         alpha=alpha, power=power),
    }
    return {
        "detectable": detectable_n,
        "C4_gated_design": {
            "W1_EXT_16_origins_detectable_rmse": round(detectable_c4, 4),
            "REAL_TIME_only_8_origins_detectable_rmse": round(detectable_c4_rt, 4),
            "sufficient_for_5_to_10pct": False,
            "reason": ("16 (and 8 REAL_TIME-only) recession origins can only detect a very large "
                       "effect; the 0.3 C4 primary test had 16 origins and is underpowered"),
        },
        "T2_external_anchored_design": {
            "SPF_paired_91_origins_detectable_rmse": round(detectable_spf, 4),
            "sufficient_for_10pct": detectable_spf <= 0.10,
            "sufficient_for_7_5pct": detectable_spf <= 0.075,
            "sufficient_for_5pct": detectable_spf <= 0.05,
        },
    }


def format_tables(report: dict) -> list:
    lines = [f"norm backend: {report['parameters']['norm_backend']}; "
             f"alpha(one-sided)={report['parameters']['alpha_one_sided']}, "
             f"power={report['parameters']['power']}, CV_d central={report['parameters']['cv_d_central']}"]
    lines.append("measured CV_d (docs/95 paired experiment):")
    for name, row in report["measured_cv_d"].items():
        lines.append(f"  {name:24s} n={row['n']:3d} CV_d={row['cv_d']:.3f}")
    lines.append("required n (CV_d=0.40, m=1):")
    for row in report["required_n"]:
        if abs(row["cv_d"] - 0.40) < 1e-9 and row["family"] == 1:
            lines.append(f"  RMSE improvement {row['rmse_improvement'] * 100:5.1f}% -> "
                         f"{row['required_n']:5d} paired origins")
    lines.append("available outcomes (CV_d=0.40, m=1):")
    for row in report["available_outcomes"]:
        lines.append(f"  {row['source']:42s} n={row['available_n']:3d}  "
                     f"detectable RMSE improvement {row['detectable_rmse_improvement'] * 100:5.1f}%")
    lines.append("verdict:")
    verdict = report["verdict"]
    lines.append(f"  C4 16 origins -> detectable RMSE {verdict['C4_gated_design']['W1_EXT_16_origins_detectable_rmse'] * 100:.1f}% "
                 f"(REAL_TIME-only 8 -> {verdict['C4_gated_design']['REAL_TIME_only_8_origins_detectable_rmse'] * 100:.1f}%)")
    lines.append(f"  SPF paired 91 origins -> detectable RMSE "
                 f"{verdict['T2_external_anchored_design']['SPF_paired_91_origins_detectable_rmse'] * 100:.1f}%")
    return lines


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="P2 power gate for preregistration 0.4")
    parser.add_argument("--cv", type=float, default=DEFAULT_CV,
                        help="central CV_d of the paired loss differential")
    parser.add_argument("--alpha", type=float, default=ALPHA)
    parser.add_argument("--power", type=float, default=POWER)
    parser.add_argument("--json", action="store_true", help="print the machine-readable report")
    args = parser.parse_args(argv)
    report = build_report(cv_d=args.cv, alpha=args.alpha, power=args.power)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        for line in format_tables(report):
            print(line)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
