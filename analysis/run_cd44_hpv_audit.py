#!/usr/bin/env python3
from __future__ import annotations

import argparse
import sys

from lib.audit import run_audit
from lib.reporting import write_outputs


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run the CD44/HPV audit pipeline against the dissertation CSV."
    )
    parser.add_argument(
        "--data",
        required=True,
        help="Path to the semicolon-separated dissertation CSV.",
    )
    parser.add_argument(
        "--spec",
        required=True,
        help="Path to the declarative audit spec JSON.",
    )
    parser.add_argument(
        "--out",
        required=True,
        help="Output prefix, e.g. results/cd44_hpv_audit",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    report = run_audit(args.data, args.spec)
    outputs = write_outputs(report, args.out)

    mismatch_count = sum(
        1 for result in report["results"] if result["comparison"]["status"] == "mismatch"
    )
    not_verifiable_count = sum(
        1
        for result in report["results"]
        if result["comparison"]["status"] == "not_verifiable"
    )

    print("Audit completed.")
    print(f"- Markdown: {outputs['markdown']}")
    print(f"- JSON: {outputs['json']}")
    print(f"- Tables: {outputs['tables_dir']}")
    print(
        f"- Checks: {len(report['results'])}, mismatches: {mismatch_count}, "
        f"not verifiable: {not_verifiable_count}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())

