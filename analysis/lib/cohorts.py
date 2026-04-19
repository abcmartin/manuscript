from __future__ import annotations

from typing import Any

import pandas as pd


def apply_filters(frame: pd.DataFrame, filters: dict[str, Any] | None) -> pd.DataFrame:
    if not filters:
        return frame.copy()

    filtered = frame.copy()
    for column, expected in filters.items():
        filtered = filtered.loc[filtered[column] == expected]
    return filtered.copy()


def build_complete_case_cohort(
    frame: pd.DataFrame,
    filters: dict[str, Any] | None,
    required_columns: list[str],
) -> dict[str, Any]:
    base_frame = apply_filters(frame, filters)
    missingness = {column: int(base_frame[column].isna().sum()) for column in required_columns}
    complete_frame = base_frame.dropna(subset=required_columns).copy()
    return {
        "filters": filters or {},
        "required_columns": required_columns,
        "base_n": int(len(base_frame)),
        "complete_case_n": int(len(complete_frame)),
        "excluded_n": int(len(base_frame) - len(complete_frame)),
        "missingness": missingness,
        "frame": complete_frame,
    }

