from __future__ import annotations

from pathlib import Path
from typing import Iterable

import pandas as pd

MISSING_TOKENS = {"", "-999", "-100"}

NUMERIC_COLUMNS = {
    "CD44Int01",
    "HPV16",
    "p16",
    "LRRK",
    "Fernmetastasen",
    "Tod",
    "ECEStatus",
    "Mundhöhle",
    "Oropharynx",
    "Hypopharynx",
    "lrrtime",
    "mettime",
    "todtime",
}


def _strip_strings(frame: pd.DataFrame) -> pd.DataFrame:
    for column in frame.columns:
        if pd.api.types.is_object_dtype(frame[column]) or pd.api.types.is_string_dtype(
            frame[column]
        ):
            frame[column] = frame[column].map(
                lambda value: value.strip() if isinstance(value, str) else value
            )
    return frame


def _coerce_numeric(series: pd.Series) -> pd.Series:
    normalized = series.astype("string").str.replace(",", ".", regex=False)
    return pd.to_numeric(normalized, errors="coerce")


def ensure_columns(frame: pd.DataFrame, columns: Iterable[str]) -> None:
    missing = [column for column in columns if column not in frame.columns]
    if missing:
        raise KeyError(f"Dataset is missing required columns: {', '.join(missing)}")


def load_dataset(path: str | Path) -> pd.DataFrame:
    csv_path = Path(path)
    frame = pd.read_csv(
        csv_path,
        sep=";",
        dtype=str,
        keep_default_na=False,
        encoding="utf-8-sig",
    )
    frame = _strip_strings(frame)
    frame = frame.replace(list(MISSING_TOKENS), pd.NA)

    for column in NUMERIC_COLUMNS:
        if column in frame.columns:
            frame[column] = _coerce_numeric(frame[column])

    return frame


def dataset_overview(frame: pd.DataFrame) -> dict:
    cd44_missing = int(frame["CD44Int01"].isna().sum()) if "CD44Int01" in frame else None
    cd44_complete = (
        int(frame["CD44Int01"].notna().sum()) if "CD44Int01" in frame else None
    )
    rendered_missing_tokens = ["<empty>"] + sorted(token for token in MISSING_TOKENS if token)
    return {
        "rows": int(len(frame)),
        "columns": int(len(frame.columns)),
        "missing_tokens": rendered_missing_tokens,
        "cd44_complete_cases": cd44_complete,
        "cd44_missing_cases": cd44_missing,
    }
