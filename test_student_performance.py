import json
import tempfile
import unittest
from pathlib import Path

import pandas as pd

from src.student_performance import assign_grade, load_and_clean, run


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SAMPLE_CSV = PROJECT_ROOT / "data" / "raw" / "student_performance.csv"


class GradeTests(unittest.TestCase):
    def test_grade_boundaries(self):
        self.assertEqual(assign_grade(100), "A")
        self.assertEqual(assign_grade(90), "A")
        self.assertEqual(assign_grade(89.99), "B")
        self.assertEqual(assign_grade(80), "B")
        self.assertEqual(assign_grade(79.99), "C")
        self.assertEqual(assign_grade(70), "C")
        self.assertEqual(assign_grade(60), "D")
        self.assertEqual(assign_grade(50), "E")
        self.assertEqual(assign_grade(49.99), "F")


class CleaningTests(unittest.TestCase):
    def test_sample_dedupes_validates_and_imputes(self):
        cleaned, audit = load_and_clean(SAMPLE_CSV)
        self.assertEqual(audit["source_rows"], 61)
        self.assertEqual(audit["duplicate_rows_removed"], 1)
        self.assertEqual(audit["cleaned_rows"], 60)
        self.assertEqual(audit["invalid_values_replaced_with_missing"]["History"], 1)
        self.assertEqual(audit["invalid_values_replaced_with_missing"]["Attendance_Pct"], 1)
        self.assertEqual(int(cleaned.isna().sum().sum()), 0)
        self.assertTrue(cleaned["Average_Mark"].between(0, 100).all())
        self.assertTrue(cleaned["Attendance_Pct"].between(0, 100).all())
        self.assertEqual(cleaned["Student_ID"].nunique(), 60)

    def test_missing_required_column_raises(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.csv"
            pd.DataFrame({"Student_ID": ["S1"]}).to_csv(path, index=False)
            with self.assertRaisesRegex(ValueError, "missing required columns"):
                load_and_clean(path)


class PipelineTests(unittest.TestCase):
    def test_pipeline_writes_expected_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "out"
            summary = run(SAMPLE_CSV, output)
            self.assertEqual(summary["student_count"], 60)
            self.assertAlmostEqual(summary["pass_percentage"] + summary["failure_percentage"], 100.0)
            expected = [
                output / "cleaned" / "student_performance_cleaned.csv",
                output / "results" / "analysis_summary.json",
                output / "results" / "analysis_report.md",
                output / "results" / "student_performance.csv",
                output / "results" / "students_requiring_improvement.csv",
                output / "results" / "subject_averages.csv",
                output / "results" / "grade_distribution.csv",
            ]
            expected += [output / "charts" / name for name in (
                "subject_averages.png", "grade_distribution.png", "student_performance.png",
                "marks_distribution.png", "attendance_vs_performance.png")]
            for path in expected:
                with self.subTest(path=path.name):
                    self.assertTrue(path.is_file(), f"Missing output: {path}")
                    self.assertGreater(path.stat().st_size, 0)
            written_summary = json.loads((output / "results" / "analysis_summary.json").read_text())
            self.assertEqual(written_summary["student_count"], 60)


if __name__ == "__main__":
    unittest.main()
