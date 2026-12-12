# Project documentation

## Purpose

This project demonstrates an end-to-end Python workflow for a student academic-performance CSV: validation, missing-value handling, descriptive analysis, visual reporting, and reproducible output files.

## Dataset design

`data/raw/student_performance.csv` is an original, deterministic synthetic sample created for this project. It contains 60 sample student identities, one exact duplicate row, deliberately missing values, and deliberately invalid numeric values. The sample is designed to exercise each cleaning step and is not a survey or a record of actual learners. The dataset-generation seed and row setup are fixed so that the project is repeatable. Run `python scripts/generate_sample_data.py` from the repository root to recreate the source CSV.

### Data dictionary

| Column | Meaning | Valid range or example |
|---|---|---|
| `Student_ID` | Unique sample identifier | `S001` |
| `Name` | Non-identifying sample label | `Student 001` |
| `Class` | Sample grade group | `Grade 9` through `Grade 12` |
| `Mathematics` | Mathematics mark | 0–100 |
| `Science` | Science mark | 0–100 |
| `English` | English mark | 0–100 |
| `History` | History mark | 0–100 |
| `Computer_Science` | Computer Science mark | 0–100 |
| `Attendance_Pct` | Attendance percentage | 0–100 |
| `Study_Hours_Per_Week` | Weekly study time | 0–40 hours |

## Processing decisions

1. Load the CSV with Pandas and verify that every required input column exists.
2. Count and remove exact duplicate rows, preserving the first occurrence.
3. Convert numeric columns to numbers. Non-numeric values and values outside the stated ranges are considered missing.
4. Remove rows that lack student ID, name, or class because those records cannot be attributed reliably.
5. Fill remaining numeric gaps with the median of each column's valid values. The application records original missing counts, invalid-value counts, and the final completeness check in `analysis_summary.json`.
6. Calculate the mean of five subject marks for each student. Calculate each subject average from the cleaned subject marks.
7. Assign grades from A to F using the thresholds in the README. A pass is a student average of at least 50.
8. Flag for review any student with an average below 60 or attendance below 75%. This flag is only a simple screening rule.

## Analysis methods

NumPy is used for core array summaries and percentage calculations. Pandas handles loading, validation, transformation, grouping, and CSV outputs. Matplotlib renders the charts. The attendance relationship is reported as Pearson correlation when both variables vary; it is a descriptive measure and does not establish causality.

The five charts are subject averages, grade distribution, the lowest and highest student averages, the distribution of all subject marks, and attendance versus student average. `student_performance.png` shows up to five lowest and five highest averages so a class-sized chart stays readable.

## Output inventory

- `output/cleaned/student_performance_cleaned.csv` — complete cleaned records with `Average_Mark`, `Grade`, and `Result` columns.
- `output/results/analysis_summary.json` — aggregate statistics, thresholds, data-cleaning log, and counts.
- `output/results/analysis_report.md` — readable findings for the current run.
- `output/results/student_performance.csv` — compact per-student outcomes.
- `output/results/students_requiring_improvement.csv` — students meeting the review rule.
- `output/results/subject_averages.csv` and `output/results/grade_distribution.csv` — summary tables.
- `output/charts/*.png` — five report-ready charts.

## Validation and tests

Run the application from the repository root using `python src/student_performance.py`. Run `python -m unittest discover -s tests -v` to test grade boundaries, data-quality handling, and generated outputs. The tests rely only on the dependencies listed in `requirements.txt` and Python's standard library.

## Limitations and responsible use

The bundled dataset is fictional and intentionally small. It must not be used to infer real student outcomes. Median imputation can shift student means, especially when real missingness is systematic. The grade and pass thresholds are project choices, not universal standards. Attendance and marks can be associated without a causal link. Never upload identifiable student records to a public repository; remove direct identifiers and follow applicable consent, privacy, and retention requirements before analyzing real records.
