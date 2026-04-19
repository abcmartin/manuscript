from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
from scipy.stats import chi2_contingency, fisher_exact


def compute_crosstab(
    frame: pd.DataFrame,
    row_var: str,
    col_var: str,
    row_levels: list[int],
    col_levels: list[int],
    row_labels: dict[str, str],
    col_labels: dict[str, str],
    positive_row_level: int | None = None,
    positive_col_level: int | None = None,
) -> dict[str, Any]:
    table = pd.crosstab(
        pd.Categorical(frame[row_var], categories=row_levels, ordered=True),
        pd.Categorical(frame[col_var], categories=col_levels, ordered=True),
        dropna=False,
    )
    observed = table.astype(int)
    matrix = observed.values.astype(int)

    chi2, chi2_p, _, expected = chi2_contingency(matrix, correction=False)
    min_expected = float(expected.min())

    association = {
        "min_expected": min_expected,
        "chi2_statistic": float(chi2),
        "chi2_p_value": float(chi2_p),
    }

    if min_expected < 5:
        odds_ratio, fisher_p = fisher_exact(matrix)
        association.update(
            {
                "selected_test": "fisher_exact",
                "selected_p_value": float(fisher_p),
                "odds_ratio": float(odds_ratio),
            }
        )
    else:
        association.update(
            {
                "selected_test": "chi_square",
                "selected_p_value": float(chi2_p),
                "odds_ratio": None,
            }
        )

    result = {
        "status": "ok",
        "n_complete_cases": int(len(frame)),
        "observed": observed.to_dict(),
        "matrix": matrix.tolist(),
        "row_levels": row_levels,
        "col_levels": col_levels,
        "row_labels": row_labels,
        "col_labels": col_labels,
        "association_test": association,
    }

    if positive_row_level is not None and positive_col_level is not None:
        negative_row_levels = [level for level in row_levels if level != positive_row_level]
        negative_col_levels = [level for level in col_levels if level != positive_col_level]
        if len(negative_row_levels) != 1 or len(negative_col_levels) != 1:
            raise ValueError("Predictive metrics require exactly one positive and one negative level.")

        negative_row_level = negative_row_levels[0]
        negative_col_level = negative_col_levels[0]

        tp = int(observed.loc[positive_row_level, positive_col_level])
        fn = int(observed.loc[negative_row_level, positive_col_level])
        fp = int(observed.loc[positive_row_level, negative_col_level])
        tn = int(observed.loc[negative_row_level, negative_col_level])

        def _safe_div(numerator: int, denominator: int) -> float | None:
            if denominator == 0:
                return None
            return float(numerator / denominator)

        result["predictive_metrics"] = {
            "tp": tp,
            "fn": fn,
            "fp": fp,
            "tn": tn,
            "sensitivity": _safe_div(tp, tp + fn),
            "specificity": _safe_div(tn, tn + fp),
            "ppv": _safe_div(tp, tp + fp),
            "npv": _safe_div(tn, tn + fn),
        }

    return result

