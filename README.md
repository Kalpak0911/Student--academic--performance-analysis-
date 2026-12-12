# Student Academic Performance Analysis Using Python

A reproducible command-line project that cleans and analyzes a student marks CSV with **Python, NumPy, Pandas, and Matplotlib**. It reports student and class performance, flags records for review, and writes five charts and tabular results.

> **Dataset note:** The included 60-student cohort is synthetic and exists only to demonstrate the workflow. It contains no real student records. Do not use the sample results to make decisions about actual students.

## What the project does

- Loads a CSV with student identifiers, five subject marks, attendance, and study hours.
- Detects and removes exact duplicate rows.
- Validates marks and attendance in the 0–100 range, plus study hours in the 0–40 range.
- Converts invalid numeric entries to missing values, then fills numeric gaps with the valid column median.
- Calculates student averages, subject averages, overall class average, grade distribution, pass/failure percentages, strongest and weakest subjects, and attendance/marks correlation.
- Flags students with an average below 60 or attendance below 75% for educator review.
- Saves cleaned data, CSV/JSON/Markdown analysis outputs, and five Matplotlib charts.

## Grading and pass rules

| Average mark | Grade |
|---:|:---:|
| 90–100 | A |
| 80–89.99 | B |
| 70–79.99 | C |
| 60–69.99 | D |
| 50–59.99 | E |
| Below 50 | F |

A student passes when the mean across all five subjects is at least 50. The support flag is a simple review rule, not a diagnosis or a substitute for educator judgment.

## Findings from the bundled sample

The current synthetic sample contains 60 unique students after duplicate removal. The class average is 71.03, and 96.67% of students pass. Computer Science has the highest subject average (74.03), while History has the lowest (67.28). Thirteen students meet the simple support-review rule. Attendance and average marks have a weak positive correlation (r = 0.179) in this generated cohort.

## Technologies

- Python 3.10 or later
- NumPy
- Pandas
- Matplotlib
- Python standard library (`argparse`, `json`, `pathlib`, `unittest`)

## Installation

Download and extract the project archive, or clone the public repository once it is available. Run the commands below from the project root.

```bash
cd student-academic-performance-analysis
python -m venv .venv
```

Activate the environment, then install the dependencies:

```bash
# macOS/Linux
source .venv/bin/activate

# Windows PowerShell
.venv\Scripts\Activate.ps1

pip install -r requirements.txt
```

## Regenerate the sample dataset

The checked-in CSV can be recreated with its fixed seed and deliberate missing, invalid, and duplicate records:

```bash
python scripts/generate_sample_data.py
```

## Run the analysis

From the repository root:

```bash
python src/student_performance.py
```

Use another CSV or output folder with the optional arguments:

```bash
python src/student_performance.py --input path/to/students.csv --output-dir path/to/output
```

The input CSV must include `Student_ID`, `Name`, `Class`, `Mathematics`, `Science`, `English`, `History`, `Computer_Science`, `Attendance_Pct`, and `Study_Hours_Per_Week`. Marks and attendance must be percentages from 0 to 100. Study hours must be from 0 to 40.

## Outputs

The run writes files under `output/`:

- `cleaned/student_performance_cleaned.csv` — deduplicated and validated data with averages, grades, and pass/fail outcomes.
- `results/analysis_summary.json` — machine-readable summary and cleaning log.
- `results/analysis_report.md` — concise findings from the current dataset.
- `results/student_performance.csv` — per-student result table.
- `results/students_requiring_improvement.csv` — records meeting the support-review rule.
- `results/subject_averages.csv` and `results/grade_distribution.csv` — summarized tables.
- `charts/` — the five charts shown below.

## Charts

### Subject averages

![Bar chart of average marks by subject](output/charts/subject_averages.png)

### Grade distribution

![Pie chart of grade counts](output/charts/grade_distribution.png)

### Student performance comparison

![Comparison of lowest and highest student averages](output/charts/student_performance.png)

### Marks distribution

![Histogram of subject marks](output/charts/marks_distribution.png)

### Attendance and performance

![Scatter plot of attendance and student average](output/charts/attendance_vs_performance.png)

## Tests

Run the standard-library test suite from the repository root:

```bash
python -m unittest discover -s tests -v
```

## Repository layout

```text
.
├── data/raw/student_performance.csv
├── docs/project_documentation.md
├── output/
│   ├── charts/
│   ├── cleaned/
│   └── results/
├── scripts/generate_sample_data.py
├── src/student_performance.py
├── tests/test_student_performance.py
├── README.md
└── requirements.txt
```

## Interpretation and privacy

This is a learning project for descriptive analysis. Synthetic sample records make the workflow reproducible without exposing student information. Median imputation is a transparent demonstration method; it can affect averages and is not automatically appropriate for every real dataset. Correlation does not establish causation. For real educational use, obtain authorization, minimize identifying data, document missing-data rules, and have qualified educators review any intervention decisions.
