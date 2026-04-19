from __future__ import annotations

import warnings
from typing import Any

import pandas as pd
from lifelines import CoxPHFitter
from lifelines.exceptions import ConvergenceError
from lifelines.statistics import logrank_test, proportional_hazard_test


def compute_logrank(
    frame: pd.DataFrame,
    time_col: str,
    event_col: str,
    group_col: str,
) -> dict[str, Any]:
    data = frame[[time_col, event_col, group_col]].dropna().copy()
    levels = sorted(data[group_col].unique().tolist())
    if len(levels) != 2:
        return {
            "status": "not_estimable",
            "reason": f"Expected two groups in {group_col}, found {len(levels)}.",
            "n_complete_cases": int(len(data)),
        }

    low_level, high_level = levels
    low_group = data.loc[data[group_col] == low_level]
    high_group = data.loc[data[group_col] == high_level]
    test = logrank_test(
        low_group[time_col],
        high_group[time_col],
        event_observed_A=low_group[event_col],
        event_observed_B=high_group[event_col],
    )
    return {
        "status": "ok",
        "n_complete_cases": int(len(data)),
        "events": int(data[event_col].sum()),
        "group_levels": [low_level, high_level],
        "group_counts": {
            str(low_level): int(len(low_group)),
            str(high_level): int(len(high_group)),
        },
        "event_counts": {
            str(low_level): int(low_group[event_col].sum()),
            str(high_level): int(high_group[event_col].sum()),
        },
        "p_value": float(test.p_value),
        "test_statistic": float(test.test_statistic),
    }


def _zero_event_guard(
    data: pd.DataFrame,
    event_col: str,
    covariates: list[str],
) -> str | None:
    for covariate in covariates:
        series = data[covariate]
        if not pd.api.types.is_numeric_dtype(series):
            continue
        levels = sorted(series.dropna().unique().tolist())
        if len(levels) != 2:
            continue
        event_counts = data.groupby(covariate)[event_col].sum()
        if (event_counts == 0).any():
            offending = ", ".join(str(level) for level, value in event_counts.items() if value == 0)
            return (
                f"Covariate {covariate} has zero events in level(s) {offending}; "
                "model is structurally not identifiable."
            )
    return None


def fit_cox_model(
    frame: pd.DataFrame,
    time_col: str,
    event_col: str,
    covariates: list[str],
    guard_zero_event_covariates: list[str] | None = None,
) -> dict[str, Any]:
    required = [time_col, event_col, *covariates]
    data = frame[required].dropna().copy()
    events = int(data[event_col].sum())
    if len(data) == 0 or events == 0:
        return {
            "status": "not_estimable",
            "reason": "No complete-case observations with events available.",
            "n_complete_cases": int(len(data)),
            "events": events,
        }

    if guard_zero_event_covariates:
        guarded = _zero_event_guard(data, event_col, guard_zero_event_covariates)
        if guarded:
            return {
                "status": "not_estimable",
                "reason": guarded,
                "n_complete_cases": int(len(data)),
                "events": events,
            }

    data = data.astype(float)

    warnings_payload: list[str] = []
    fitter = CoxPHFitter()
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        try:
            fitter.fit(data, duration_col=time_col, event_col=event_col, show_progress=False)
        except ConvergenceError as error:
            return {
                "status": "not_estimable",
                "reason": str(error),
                "n_complete_cases": int(len(data)),
                "events": events,
            }
        warnings_payload = [str(item.message) for item in caught]

    summary = fitter.summary
    covariate_results = {}
    for covariate in covariates:
        covariate_results[covariate] = {
            "hr": float(summary.loc[covariate, "exp(coef)"]),
            "ci_low": float(summary.loc[covariate, "exp(coef) lower 95%"]),
            "ci_high": float(summary.loc[covariate, "exp(coef) upper 95%"]),
            "p_value": float(summary.loc[covariate, "p"]),
        }

    ph_test = proportional_hazard_test(fitter, data, time_transform="rank")
    ph_summary = ph_test.summary
    ph_p_values = {
        covariate: float(ph_summary.loc[covariate, "p"]) for covariate in ph_summary.index
    }
    ph_violations = [covariate for covariate, p_value in ph_p_values.items() if p_value < 0.05]

    return {
        "status": "ok",
        "n_complete_cases": int(len(data)),
        "events": events,
        "covariates": covariate_results,
        "concordance_index": float(fitter.concordance_index_),
        "log_likelihood": float(fitter.log_likelihood_),
        "warnings": warnings_payload,
        "ph_diagnostics": {
            "status": "potential_violation" if ph_violations else "ok",
            "violations": ph_violations,
            "p_values": ph_p_values,
        },
    }
