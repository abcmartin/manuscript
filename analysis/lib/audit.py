from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .cohorts import build_complete_case_cohort
from .crosstabs import compute_crosstab
from .data import dataset_overview, ensure_columns, load_dataset
from .reporting import compare_check
from .survival import compute_logrank, fit_cox_model


def load_spec(path: str | Path) -> dict[str, Any]:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def _source_summary(spec_check: dict[str, Any]) -> str:
    source = spec_check.get("source", {})
    parts = [source.get("type"), source.get("reference")]
    note = source.get("note")
    summary = ": ".join(part for part in parts if part)
    if note:
        summary = f"{summary} ({note})" if summary else note
    return summary or "Unspecified source"


def _run_crosstab_check(frame, spec_check):
    required_columns = [spec_check["row_var"], spec_check["col_var"]]
    cohort = build_complete_case_cohort(frame, spec_check.get("filters"), required_columns)
    actual = compute_crosstab(
        cohort["frame"],
        row_var=spec_check["row_var"],
        col_var=spec_check["col_var"],
        row_levels=spec_check["row_levels"],
        col_levels=spec_check["col_levels"],
        row_labels=spec_check["row_labels"],
        col_labels=spec_check["col_labels"],
        positive_row_level=spec_check.get("positive_row_level"),
        positive_col_level=spec_check.get("positive_col_level"),
    )
    return cohort, actual


def _run_logrank_check(frame, spec_check):
    required_columns = [spec_check["time_col"], spec_check["event_col"], spec_check["group_col"]]
    cohort = build_complete_case_cohort(frame, spec_check.get("filters"), required_columns)
    actual = compute_logrank(
        cohort["frame"],
        time_col=spec_check["time_col"],
        event_col=spec_check["event_col"],
        group_col=spec_check["group_col"],
    )
    return cohort, actual


def _run_univariable_cox_check(frame, spec_check):
    required_columns = [spec_check["time_col"], spec_check["event_col"], spec_check["group_col"]]
    cohort = build_complete_case_cohort(frame, spec_check.get("filters"), required_columns)
    actual = fit_cox_model(
        cohort["frame"],
        time_col=spec_check["time_col"],
        event_col=spec_check["event_col"],
        covariates=[spec_check["group_col"]],
        guard_zero_event_covariates=spec_check.get("guard_zero_event_covariates"),
    )
    return cohort, actual


def _run_multivariable_cox_check(frame, spec_check):
    required_columns = [spec_check["time_col"], spec_check["event_col"], *spec_check["covariates"]]
    cohort = build_complete_case_cohort(frame, spec_check.get("filters"), required_columns)
    actual = fit_cox_model(
        cohort["frame"],
        time_col=spec_check["time_col"],
        event_col=spec_check["event_col"],
        covariates=spec_check["covariates"],
        guard_zero_event_covariates=spec_check.get("guard_zero_event_covariates"),
    )
    return cohort, actual


RUNNERS = {
    "crosstabs": _run_crosstab_check,
    "logrank": _run_logrank_check,
    "univariable_cox": _run_univariable_cox_check,
    "multivariable_cox": _run_multivariable_cox_check,
}


def run_audit(data_path: str | Path, spec_path: str | Path) -> dict[str, Any]:
    spec = load_spec(spec_path)
    dataset = load_dataset(data_path)

    referenced_columns = set()
    for category, checks in spec["checks"].items():
        for spec_check in checks:
            if category == "crosstabs":
                referenced_columns.update([spec_check["row_var"], spec_check["col_var"]])
            elif category in {"logrank", "univariable_cox"}:
                referenced_columns.update(
                    [spec_check["time_col"], spec_check["event_col"], spec_check["group_col"]]
                )
            elif category == "multivariable_cox":
                referenced_columns.update(
                    [spec_check["time_col"], spec_check["event_col"], *spec_check["covariates"]]
                )
            referenced_columns.update((spec_check.get("filters") or {}).keys())

    ensure_columns(dataset, referenced_columns)

    results = []
    grouped = {category: [] for category in RUNNERS}
    for category, checks in spec["checks"].items():
        for spec_check in checks:
            cohort, actual = RUNNERS[category](dataset, spec_check)
            comparison = compare_check(category, spec_check, actual)
            result = {
                "id": spec_check["id"],
                "label": spec_check["label"],
                "category": category,
                "spec": spec_check,
                "source_summary": _source_summary(spec_check),
                "cohort": {
                    key: value
                    for key, value in cohort.items()
                    if key != "frame"
                },
                "actual": actual,
                "comparison": comparison,
            }
            results.append(result)
            grouped[category].append(result)

    return {
        "metadata": {
            "title": spec["metadata"]["title"],
            "data_path": str(Path(data_path)),
            "spec_path": str(Path(spec_path)),
            "dataset_overview": dataset_overview(dataset),
            "references": spec["metadata"]["references"],
        },
        "results": results,
        "grouped": grouped,
    }

