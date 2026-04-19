from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from analysis.lib.audit import run_audit
from analysis.lib.data import load_dataset

DATA_PATH = ROOT / "context/Statisik/corrected_Daten_für Martin Kopie.csv"
SPEC_PATH = ROOT / "analysis/config/cd44_hpv_audit.json"
CLI_PATH = ROOT / "analysis/run_cd44_hpv_audit.py"


class LoadDatasetTests(unittest.TestCase):
    def test_load_dataset_handles_missing_tokens_and_decimal_comma(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            csv_path = Path(temp_dir) / "mini.csv"
            csv_path.write_text(
                "CD44Int01;lrrtime;HPV16\n"
                "-100;64,3;1\n"
                "-999;;0\n"
                " ;10,0;1\n"
                "1;2,5;0\n",
                encoding="utf-8",
            )

            frame = load_dataset(csv_path)

        self.assertTrue(pd.isna(frame.loc[0, "CD44Int01"]))
        self.assertTrue(pd.isna(frame.loc[1, "CD44Int01"]))
        self.assertTrue(pd.isna(frame.loc[2, "CD44Int01"]))
        self.assertEqual(frame.loc[3, "CD44Int01"], 1.0)
        self.assertAlmostEqual(frame.loc[0, "lrrtime"], 64.3)
        self.assertTrue(pd.isna(frame.loc[1, "lrrtime"]))
        self.assertAlmostEqual(frame.loc[2, "lrrtime"], 10.0)
        self.assertAlmostEqual(frame.loc[3, "lrrtime"], 2.5)


class AuditIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.report = run_audit(DATA_PATH, SPEC_PATH)
        cls.results = {result["id"]: result for result in cls.report["results"]}

    def test_dataset_overview_matches_expected_cd44_missingness(self) -> None:
        overview = self.report["metadata"]["dataset_overview"]
        self.assertEqual(overview["rows"], 221)
        self.assertEqual(overview["cd44_complete_cases"], 195)
        self.assertEqual(overview["cd44_missing_cases"], 26)

    def test_core_crosstabs_are_reproduced(self) -> None:
        hpv16 = self.results["ct_cd44_hpv16"]
        self.assertEqual(hpv16["actual"]["matrix"], [[14, 30], [116, 35]])
        self.assertEqual(hpv16["comparison"]["status"], "match")

        lrrk = self.results["ct_cd44_lrrk"]
        self.assertEqual(lrrk["actual"]["matrix"], [[43, 1], [123, 28]])
        self.assertEqual(lrrk["comparison"]["status"], "match")
        self.assertAlmostEqual(
            lrrk["actual"]["predictive_metrics"]["sensitivity"],
            28 / 29,
        )

    def test_oropharynx_lrc_mismatch_is_reported_explicitly(self) -> None:
        result = self.results["lr_oro_lrc"]
        self.assertEqual(result["comparison"]["status"], "mismatch")
        self.assertAlmostEqual(result["actual"]["p_value"], 0.09045309808234164)
        self.assertEqual(result["spec"]["expected"]["p_value"], 0.009)

    def test_hpv_negative_multivariable_lrc_is_marked_not_estimable(self) -> None:
        result = self.results["mv_hpvneg_lrc"]
        self.assertEqual(result["actual"]["status"], "not_estimable")
        self.assertEqual(result["comparison"]["status"], "match")
        self.assertIn("zero events", result["actual"]["reason"])


class CLISmokeTests(unittest.TestCase):
    def test_cli_generates_markdown_json_and_csv_outputs(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            output_prefix = Path(temp_dir) / "cd44_hpv_audit"
            completed = subprocess.run(
                [
                    sys.executable,
                    str(CLI_PATH),
                    "--data",
                    str(DATA_PATH),
                    "--spec",
                    str(SPEC_PATH),
                    "--out",
                    str(output_prefix),
                ],
                cwd=ROOT,
                capture_output=True,
                text=True,
                check=False,
            )

            self.assertEqual(completed.returncode, 0, completed.stderr)
            self.assertIn("Audit completed.", completed.stdout)
            self.assertTrue(output_prefix.with_suffix(".md").exists())
            self.assertTrue(output_prefix.with_suffix(".json").exists())
            self.assertTrue((output_prefix.parent / "cd44_hpv_audit_tables").exists())


if __name__ == "__main__":
    unittest.main()
