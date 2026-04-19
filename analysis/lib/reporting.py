from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd


def _compare_scalar(actual: float, expected: float, tolerance: float) -> dict[str, Any]:
    delta = actual - expected
    exact = abs(delta) < 1e-12
    within_tolerance = abs(delta) <= tolerance
    return {
        "actual": actual,
        "expected": expected,
        "delta": delta,
        "exact": exact,
        "within_tolerance": within_tolerance,
        "status": "match" if exact else "tolerance_match" if within_tolerance else "mismatch",
    }


def _aggregate_status(comparisons: list[dict[str, Any]]) -> str:
    if not comparisons:
        return "not_verifiable"
    statuses = {comparison["status"] for comparison in comparisons}
    if statuses == {"match"}:
        return "match"
    if statuses <= {"match", "tolerance_match"}:
        return "tolerance_match"
    return "mismatch"


def _metrics_to_compare(spec_check: dict[str, Any], default_metrics: tuple[str, ...]) -> tuple[str, ...]:
    configured = spec_check.get("compare_metrics")
    if configured:
        return tuple(configured)
    return default_metrics


def _build_reason_from_details(details: list[dict[str, Any]]) -> str:
    mismatching = [detail for detail in details if detail.get("status") == "mismatch"]
    if not mismatching:
        return ""
    detail = mismatching[0]
    metric = detail.get("metric", "metric")
    actual = detail.get("actual")
    expected = detail.get("expected")
    if actual is None or expected is None:
        return f"{metric} differs from the expected source value."
    return (
        f"{metric}: actual {_format_float(actual)} vs expected {_format_float(expected)}."
    )


def compare_check(category: str, spec_check: dict[str, Any], actual: dict[str, Any]) -> dict[str, Any]:
    comparison_policy = spec_check.get("comparison_policy")
    expected = spec_check.get("expected")

    if comparison_policy == "proxy_only":
        return {
            "status": "not_verifiable",
            "reason": spec_check.get(
                "known_issue",
                "Proxy variable used; direct verification against the original figure is not possible.",
            ),
            "details": [],
        }

    expected_status = spec_check.get("expected_model_status")
    if expected_status:
        actual_status = actual.get("status")
        status = "match" if actual_status == expected_status else "mismatch"
        return {
            "status": status,
            "reason": (
                f"Expected model status {expected_status}, observed {actual_status}."
                if status == "mismatch"
                else spec_check.get("not_estimable_reason", "")
            ).strip(),
            "details": [],
        }

    if not expected:
        return {
            "status": "not_verifiable",
            "reason": "No expected manuscript or figure value stored in the spec for this check.",
            "details": [],
        }

    tolerances = spec_check.get("tolerances", {})
    details: list[dict[str, Any]] = []

    if category == "crosstabs":
        expected_matrix = expected.get("matrix")
        if expected_matrix is not None:
            actual_matrix = actual.get("matrix", [])
            for row_index, row in enumerate(expected_matrix):
                for col_index, expected_value in enumerate(row):
                    tolerance = tolerances.get("matrix", 0.0)
                    comparison = _compare_scalar(
                        float(actual_matrix[row_index][col_index]),
                        float(expected_value),
                        float(tolerance),
                    )
                    comparison["metric"] = f"cell_{row_index}_{col_index}"
                    details.append(comparison)
        return {
            "status": _aggregate_status(details),
            "reason": _build_reason_from_details(details),
            "details": details,
        }

    if category == "logrank":
        comparison = _compare_scalar(
            float(actual["p_value"]),
            float(expected["p_value"]),
            float(tolerances.get("p_value", 0.0)),
        )
        comparison["metric"] = "p_value"
        details.append(comparison)
        return {
            "status": _aggregate_status(details),
            "reason": _build_reason_from_details(details),
            "details": details,
        }

    if category == "univariable_cox":
        if actual.get("status") != "ok":
            return {
                "status": "mismatch",
                "reason": actual.get("reason", "Model could not be estimated."),
                "details": [],
            }
        actual_metrics = actual["covariates"][spec_check["group_col"]]
        for metric_name in _metrics_to_compare(
            spec_check, ("hr", "ci_low", "ci_high", "p_value")
        ):
            if metric_name not in expected:
                continue
            comparison = _compare_scalar(
                float(actual_metrics[metric_name]),
                float(expected[metric_name]),
                float(tolerances.get(metric_name, 0.0)),
            )
            comparison["metric"] = metric_name
            details.append(comparison)
        return {
            "status": _aggregate_status(details),
            "reason": _build_reason_from_details(details),
            "details": details,
        }

    if category == "multivariable_cox":
        if actual.get("status") != "ok":
            return {
                "status": "mismatch",
                "reason": actual.get("reason", "Model could not be estimated."),
                "details": [],
            }
        for covariate, expected_bundle in expected.items():
            actual_bundle = actual["covariates"].get(covariate)
            if not actual_bundle:
                details.append(
                    {
                        "metric": covariate,
                        "status": "mismatch",
                        "reason": "Covariate missing from fitted model output.",
                    }
                )
                continue
            for metric_name in _metrics_to_compare(
                spec_check, ("hr", "ci_low", "ci_high", "p_value")
            ):
                if metric_name not in expected_bundle:
                    continue
                comparison = _compare_scalar(
                    float(actual_bundle[metric_name]),
                    float(expected_bundle[metric_name]),
                    float(tolerances.get(metric_name, 0.0)),
                )
                comparison["metric"] = f"{covariate}.{metric_name}"
                details.append(comparison)
        return {
            "status": _aggregate_status(details),
            "reason": _build_reason_from_details(details),
            "details": details,
        }

    return {
        "status": "not_verifiable",
        "reason": f"Unsupported category {category!r}.",
        "details": [],
    }


def _format_float(value: Any, digits: int = 3) -> str:
    if value is None:
        return "-"
    if isinstance(value, str):
        return value
    return f"{float(value):.{digits}f}"


def build_markdown(report: dict[str, Any]) -> str:
    lines: list[str] = []
    meta = report["metadata"]
    lines.append("# CD44/HPV Audit Report")
    lines.append("")
    lines.append("## 1. Datenbasis und Missingness je Analyse")
    lines.append("")
    lines.append(
        f"- Quelle: `{meta['data_path']}` mit Trenner `;`, Dezimalkomma und Fehlwertcodes "
        f"`{', '.join(meta['dataset_overview']['missing_tokens'])}`."
    )
    lines.append(
        f"- Beobachtungen insgesamt: {meta['dataset_overview']['rows']}."
        f" CD44 auswertbar: {meta['dataset_overview']['cd44_complete_cases']}, "
        f"fehlend: {meta['dataset_overview']['cd44_missing_cases']}."
    )
    lines.append("")
    lines.append("| Check | Kategorie | Basis-N | Complete-Case-N | Ausgeschlossen | Pflichtspalten |")
    lines.append("| --- | --- | ---: | ---: | ---: | --- |")
    for result in report["results"]:
        cohort = result["cohort"]
        lines.append(
            f"| {result['id']} | {result['category']} | {cohort['base_n']} | "
            f"{cohort['complete_case_n']} | {cohort['excluded_n']} | "
            f"{', '.join(cohort['required_columns'])} |"
        )

    lines.append("")
    lines.append("## 2. Reproduzierte Kreuztabellen und Praediktionskennwerte")
    lines.append("")
    for result in report["grouped"]["crosstabs"]:
        actual = result["actual"]
        lines.append(f"### {result['label']}")
        lines.append("")
        lines.append(
            f"- Status: `{result['comparison']['status']}`"
            + (f" - {result['comparison']['reason']}" if result["comparison"]["reason"] else "")
        )
        lines.append(f"- Quelle: {result['source_summary']}")
        matrix = actual["matrix"]
        row_levels = [str(level) for level in actual["row_levels"]]
        col_levels = [str(level) for level in actual["col_levels"]]
        row_labels = actual["row_labels"]
        col_labels = actual["col_labels"]
        lines.append("")
        lines.append(
            f"| {result['spec']['row_var']} \\ {result['spec']['col_var']} | "
            + " | ".join(col_labels[level] for level in col_levels)
            + " |"
        )
        lines.append("| --- | " + " | ".join("---:" for _ in col_levels) + " |")
        for row_index, row_level in enumerate(row_levels):
            lines.append(
                f"| {row_labels[row_level]} | "
                + " | ".join(str(matrix[row_index][col_index]) for col_index, _ in enumerate(col_levels))
                + " |"
            )
        association = actual["association_test"]
        lines.append("")
        lines.append(
            f"- Assoziationstest: `{association['selected_test']}`, "
            f"p = {_format_float(association['selected_p_value'])}, "
            f"min. erwartete Zellhaeufigkeit = {_format_float(association['min_expected'])}"
        )
        if actual.get("predictive_metrics"):
            metrics = actual["predictive_metrics"]
            lines.append(
                "- Praediktionskennwerte: "
                f"Sensitivitaet {_format_float(metrics['sensitivity'])}, "
                f"Spezifitaet {_format_float(metrics['specificity'])}, "
                f"PPV {_format_float(metrics['ppv'])}, "
                f"NPV {_format_float(metrics['npv'])}."
            )
        lines.append("")

    lines.append("## 3. Reproduzierte Log-Rank-p-Werte")
    lines.append("")
    lines.append("| Check | Label | N | Ereignisse | p (berechnet) | p (erwartet) | Status |")
    lines.append("| --- | --- | ---: | ---: | ---: | ---: | --- |")
    for result in report["grouped"]["logrank"]:
        actual = result["actual"]
        expected = result["spec"].get("expected", {})
        lines.append(
            f"| {result['id']} | {result['label']} | {actual.get('n_complete_cases', 0)} | "
            f"{actual.get('events', 0)} | {_format_float(actual.get('p_value'))} | "
            f"{_format_float(expected.get('p_value'))} | {result['comparison']['status']} |"
        )

    lines.append("")
    lines.append("## 4. Reproduzierte univariable Cox-Modelle")
    lines.append("")
    lines.append(
        "Hinweis: Fuer Tabelle 5-8 bewertet der Audit-Status primär HR und 95%-KI. "
        "Die p-Werte werden im Log-Rank-Abschnitt separat gegen die Abbildungen und den Ergebnisteil geprueft."
    )
    lines.append("")
    lines.append("| Check | Label | N | Ereignisse | HR | 95%-KI | p | Status |")
    lines.append("| --- | --- | ---: | ---: | ---: | --- | ---: | --- |")
    for result in report["grouped"]["univariable_cox"]:
        if result["actual"]["status"] == "ok":
            metrics = result["actual"]["covariates"][result["spec"]["group_col"]]
            lines.append(
                f"| {result['id']} | {result['label']} | {result['actual']['n_complete_cases']} | "
                f"{result['actual']['events']} | {_format_float(metrics['hr'])} | "
                f"{_format_float(metrics['ci_low'])} - {_format_float(metrics['ci_high'])} | "
                f"{_format_float(metrics['p_value'])} | {result['comparison']['status']} |"
            )
        else:
            lines.append(
                f"| {result['id']} | {result['label']} | {result['actual'].get('n_complete_cases', 0)} | "
                f"{result['actual'].get('events', 0)} | - | - | - | {result['comparison']['status']} |"
            )

    lines.append("")
    lines.append("## 5. Multivariable Cox-Audits inkl. PH-Diagnostik-Status")
    lines.append("")
    for result in report["grouped"]["multivariable_cox"]:
        actual = result["actual"]
        lines.append(f"### {result['label']}")
        lines.append("")
        lines.append(
            f"- Status: `{result['comparison']['status']}`"
            + (f" - {result['comparison']['reason']}" if result["comparison"]["reason"] else "")
        )
        lines.append(f"- Complete-Case-N: {actual.get('n_complete_cases', 0)}")
        lines.append(f"- Ereignisse: {actual.get('events', 0)}")
        if actual["status"] == "ok":
            ph = actual["ph_diagnostics"]
            lines.append(
                f"- PH-Diagnostik: `{ph['status']}`"
                + (
                    f" (auffaellige Kovariaten: {', '.join(ph['violations'])})"
                    if ph["violations"]
                    else ""
                )
            )
            if actual.get("warnings"):
                lines.append(f"- Modellwarnungen: {'; '.join(actual['warnings'])}")
            lines.append("")
            lines.append("| Kovariate | HR | 95%-KI | p |")
            lines.append("| --- | ---: | --- | ---: |")
            for covariate, metrics in actual["covariates"].items():
                label = result["spec"].get("covariate_labels", {}).get(covariate, covariate)
                lines.append(
                    f"| {label} | {_format_float(metrics['hr'])} | "
                    f"{_format_float(metrics['ci_low'])} - {_format_float(metrics['ci_high'])} | "
                    f"{_format_float(metrics['p_value'])} |"
                )
        else:
            lines.append(f"- Grund: {actual.get('reason', 'nicht schaetzbar')}")
        lines.append("")

    lines.append("## 6. Diskrepanzenliste")
    lines.append("")
    lines.append("| Check | Kategorie | Status | Kurzbeschreibung |")
    lines.append("| --- | --- | --- | --- |")
    for result in report["results"]:
        if result["comparison"]["status"] not in {"mismatch", "not_verifiable"}:
            continue
        reason = result["comparison"]["reason"] or "Abweichung ausserhalb der Toleranz."
        lines.append(
            f"| {result['id']} | {result['category']} | {result['comparison']['status']} | "
            f"{reason} |"
        )

    lines.append("")
    lines.append("## Referenzen")
    lines.append("")
    for reference in report["metadata"]["references"]:
        lines.append(f"- {reference}")

    return "\n".join(lines).strip() + "\n"


def write_outputs(report: dict[str, Any], output_prefix: str | Path) -> dict[str, Path]:
    output_prefix = Path(output_prefix)
    output_prefix.parent.mkdir(parents=True, exist_ok=True)
    tables_dir = output_prefix.parent / f"{output_prefix.name}_tables"
    tables_dir.mkdir(parents=True, exist_ok=True)

    markdown_path = output_prefix.with_suffix(".md")
    json_path = output_prefix.with_suffix(".json")

    markdown_path.write_text(build_markdown(report), encoding="utf-8")
    json_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    missingness_rows = []
    crosstab_rows = []
    logrank_rows = []
    univariable_rows = []
    multivariable_rows = []
    discrepancy_rows = []

    for result in report["results"]:
        cohort = result["cohort"]
        missingness_rows.append(
            {
                "id": result["id"],
                "category": result["category"],
                "label": result["label"],
                "base_n": cohort["base_n"],
                "complete_case_n": cohort["complete_case_n"],
                "excluded_n": cohort["excluded_n"],
                "required_columns": ", ".join(cohort["required_columns"]),
                "filters": json.dumps(cohort["filters"], ensure_ascii=False),
                "missingness": json.dumps(cohort["missingness"], ensure_ascii=False),
            }
        )

        if result["category"] == "crosstabs":
            actual = result["actual"]
            row_levels = [str(level) for level in actual["row_levels"]]
            col_levels = [str(level) for level in actual["col_levels"]]
            for row_index, row_level in enumerate(row_levels):
                for col_index, col_level in enumerate(col_levels):
                    crosstab_rows.append(
                        {
                            "id": result["id"],
                            "label": result["label"],
                            "row_level": actual["row_labels"][row_level],
                            "col_level": actual["col_labels"][col_level],
                            "count": actual["matrix"][row_index][col_index],
                            "status": result["comparison"]["status"],
                        }
                    )
            if actual.get("predictive_metrics"):
                metrics = actual["predictive_metrics"]
                crosstab_rows.append(
                    {
                        "id": result["id"],
                        "label": result["label"],
                        "row_level": "metrics",
                        "col_level": "sensitivity",
                        "count": metrics["sensitivity"],
                        "status": result["comparison"]["status"],
                    }
                )

        if result["category"] == "logrank":
            actual = result["actual"]
            logrank_rows.append(
                {
                    "id": result["id"],
                    "label": result["label"],
                    "n_complete_cases": actual.get("n_complete_cases"),
                    "events": actual.get("events"),
                    "p_value": actual.get("p_value"),
                    "expected_p_value": result["spec"].get("expected", {}).get("p_value"),
                    "status": result["comparison"]["status"],
                }
            )

        if result["category"] == "univariable_cox":
            actual = result["actual"]
            if actual["status"] == "ok":
                metrics = actual["covariates"][result["spec"]["group_col"]]
                univariable_rows.append(
                    {
                        "id": result["id"],
                        "label": result["label"],
                        "n_complete_cases": actual["n_complete_cases"],
                        "events": actual["events"],
                        "hr": metrics["hr"],
                        "ci_low": metrics["ci_low"],
                        "ci_high": metrics["ci_high"],
                        "p_value": metrics["p_value"],
                        "status": result["comparison"]["status"],
                    }
                )
            else:
                univariable_rows.append(
                    {
                        "id": result["id"],
                        "label": result["label"],
                        "n_complete_cases": actual.get("n_complete_cases"),
                        "events": actual.get("events"),
                        "hr": None,
                        "ci_low": None,
                        "ci_high": None,
                        "p_value": None,
                        "status": result["comparison"]["status"],
                        "reason": actual.get("reason"),
                    }
                )

        if result["category"] == "multivariable_cox":
            actual = result["actual"]
            if actual["status"] == "ok":
                for covariate, metrics in actual["covariates"].items():
                    multivariable_rows.append(
                        {
                            "id": result["id"],
                            "label": result["label"],
                            "covariate": covariate,
                            "n_complete_cases": actual["n_complete_cases"],
                            "events": actual["events"],
                            "hr": metrics["hr"],
                            "ci_low": metrics["ci_low"],
                            "ci_high": metrics["ci_high"],
                            "p_value": metrics["p_value"],
                            "ph_status": actual["ph_diagnostics"]["status"],
                            "ph_p_value": actual["ph_diagnostics"]["p_values"].get(covariate),
                            "status": result["comparison"]["status"],
                        }
                    )
            else:
                multivariable_rows.append(
                    {
                        "id": result["id"],
                        "label": result["label"],
                        "covariate": None,
                        "n_complete_cases": actual.get("n_complete_cases"),
                        "events": actual.get("events"),
                        "hr": None,
                        "ci_low": None,
                        "ci_high": None,
                        "p_value": None,
                        "ph_status": None,
                        "ph_p_value": None,
                        "status": result["comparison"]["status"],
                        "reason": actual.get("reason"),
                    }
                )

        if result["comparison"]["status"] in {"mismatch", "not_verifiable"}:
            discrepancy_rows.append(
                {
                    "id": result["id"],
                    "category": result["category"],
                    "label": result["label"],
                    "status": result["comparison"]["status"],
                    "reason": result["comparison"]["reason"],
                }
            )

    pd.DataFrame(missingness_rows).to_csv(
        tables_dir / "missingness.csv", index=False, encoding="utf-8"
    )
    pd.DataFrame(crosstab_rows).to_csv(
        tables_dir / "crosstabs.csv", index=False, encoding="utf-8"
    )
    pd.DataFrame(logrank_rows).to_csv(
        tables_dir / "logrank.csv", index=False, encoding="utf-8"
    )
    pd.DataFrame(univariable_rows).to_csv(
        tables_dir / "univariable_cox.csv", index=False, encoding="utf-8"
    )
    pd.DataFrame(multivariable_rows).to_csv(
        tables_dir / "multivariable_cox.csv", index=False, encoding="utf-8"
    )
    pd.DataFrame(discrepancy_rows).to_csv(
        tables_dir / "discrepancies.csv", index=False, encoding="utf-8"
    )

    return {
        "markdown": markdown_path,
        "json": json_path,
        "tables_dir": tables_dir,
    }
