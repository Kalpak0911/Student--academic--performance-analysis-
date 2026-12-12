"""Analyze a student academic-performance CSV with Pandas, NumPy, and Matplotlib.

The bundled cohort is a synthetic teaching dataset. It is not real student data.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

SUBJECTS = ["Mathematics", "Science", "English", "History", "Computer_Science"]
MARK_COLUMNS = SUBJECTS
IDENTIFIER_COLUMNS = ["Student_ID", "Name", "Class"]
REQUIRED_COLUMNS = IDENTIFIER_COLUMNS + MARK_COLUMNS + ["Attendance_Pct", "Study_Hours_Per_Week"]
GRADE_ORDER = ["A", "B", "C", "D", "E", "F"]


def assign_grade(average: float) -> str:
    """Map an average mark onto the project's defined grading scale."""
    if average >= 90:
        return "A"
    if average >= 80:
        return "B"
    if average >= 70:
        return "C"
    if average >= 60:
        return "D"
    if average >= 50:
        return "E"
    return "F"


def load_and_clean(input_path: Path) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Load, validate, deduplicate, and impute the source dataset.

    Numeric values outside the stated ranges are treated as missing, then filled
    with the median of the valid values in their column. Essential identity
    fields are required to remain present and are not fabricated.
    """
    raw = pd.read_csv(input_path)
    missing_columns = sorted(set(REQUIRED_COLUMNS) - set(raw.columns))
    if missing_columns:
        raise ValueError(f"Dataset is missing required columns: {', '.join(missing_columns)}")

    raw_rows = int(len(raw))
    duplicate_mask = raw.duplicated(keep="first")
    duplicate_rows_removed = int(duplicate_mask.sum())
    df = raw.loc[~duplicate_mask, REQUIRED_COLUMNS].copy()

    missing_before = {str(k): int(v) for k, v in df.isna().sum().items()}
    numeric_columns = MARK_COLUMNS + ["Attendance_Pct", "Study_Hours_Per_Week"]
    for col in numeric_columns:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # Marks and attendance are percentages; study hours are constrained to 0-40.
    invalid_counts: dict[str, int] = {}
    for col in MARK_COLUMNS + ["Attendance_Pct"]:
        invalid = df[col].notna() & ~df[col].between(0, 100)
        invalid_counts[col] = int(invalid.sum())
        df.loc[invalid, col] = np.nan
    invalid_study = df["Study_Hours_Per_Week"].notna() & ~df["Study_Hours_Per_Week"].between(0, 40)
    invalid_counts["Study_Hours_Per_Week"] = int(invalid_study.sum())
    df.loc[invalid_study, "Study_Hours_Per_Week"] = np.nan

    # Rows without identity cannot be reliably attributed to a student.
    identity_missing = df[IDENTIFIER_COLUMNS].isna().any(axis=1)
    identity_rows_removed = int(identity_missing.sum())
    df = df.loc[~identity_missing].copy()
    for col in numeric_columns:
        if df[col].isna().all():
            raise ValueError(f"Cannot impute {col}: no valid numeric values are available")
        df[col] = df[col].fillna(df[col].median())

    df[MARK_COLUMNS + ["Attendance_Pct", "Study_Hours_Per_Week"]] = df[
        MARK_COLUMNS + ["Attendance_Pct", "Study_Hours_Per_Week"]
    ].astype(float)
    df["Average_Mark"] = df[MARK_COLUMNS].mean(axis=1).round(2)
    df["Grade"] = df["Average_Mark"].map(assign_grade)
    df["Result"] = np.where(df["Average_Mark"] >= 50, "Pass", "Fail")
    df = df.sort_values("Student_ID").reset_index(drop=True)

    cleaning = {
        "source_rows": raw_rows,
        "duplicate_rows_removed": duplicate_rows_removed,
        "rows_without_identity_removed": identity_rows_removed,
        "missing_values_before_cleaning": missing_before,
        "invalid_values_replaced_with_missing": invalid_counts,
        "cleaned_rows": int(len(df)),
        "missing_values_after_cleaning": {str(k): int(v) for k, v in df.isna().sum().items()},
        "imputation_method": "Column median after range validation; rows lacking identity are removed.",
    }
    return df, cleaning


def build_analysis(df: pd.DataFrame, cleaning: dict[str, Any]) -> tuple[dict[str, Any], pd.DataFrame, pd.DataFrame]:
    """Compute class, subject, grade, and attendance-performance statistics."""
    subject_means = df[SUBJECTS].mean().sort_values(ascending=False)
    grade_counts = df["Grade"].value_counts().reindex(GRADE_ORDER, fill_value=0)
    pass_count = int((df["Result"] == "Pass").sum())
    fail_count = int((df["Result"] == "Fail").sum())
    pass_pct = float(100 * pass_count / len(df)) if len(df) else 0.0
    fail_pct = float(100 * fail_count / len(df)) if len(df) else 0.0
    attendance = df["Attendance_Pct"].to_numpy(dtype=float)
    averages = df["Average_Mark"].to_numpy(dtype=float)
    corr = float(np.corrcoef(attendance, averages)[0, 1]) if len(df) > 1 and np.std(attendance) and np.std(averages) else None

    top = df.nlargest(min(5, len(df)), "Average_Mark")[["Student_ID", "Name", "Average_Mark", "Grade"]]
    low = df.nsmallest(min(5, len(df)), "Average_Mark")[["Student_ID", "Name", "Average_Mark", "Grade"]]
    needs_support = df.loc[(df["Average_Mark"] < 60) | (df["Attendance_Pct"] < 75),
                           ["Student_ID", "Name", "Average_Mark", "Grade", "Attendance_Pct", "Result"]]
    summary: dict[str, Any] = {
        "dataset_note": "Synthetic teaching dataset; records do not describe real students.",
        "student_count": int(len(df)),
        "class_average": round(float(np.mean(averages)), 2),
        "class_median": round(float(np.median(averages)), 2),
        "class_standard_deviation": round(float(np.std(averages, ddof=1)), 2) if len(df) > 1 else 0.0,
        "pass_count": pass_count,
        "fail_count": fail_count,
        "pass_percentage": round(pass_pct, 2),
        "failure_percentage": round(fail_pct, 2),
        "grade_thresholds": {"A": "90-100", "B": "80-89.99", "C": "70-79.99", "D": "60-69.99", "E": "50-59.99", "F": "below 50"},
        "pass_rule": "Pass when the mean across all five subjects is at least 50.",
        "subject_averages": {str(k): round(float(v), 2) for k, v in subject_means.items()},
        "strongest_subject": str(subject_means.index[0]),
        "weakest_subject": str(subject_means.index[-1]),
        "grade_distribution": {str(k): int(v) for k, v in grade_counts.items()},
        "attendance_average_pct": round(float(np.mean(attendance)), 2),
        "attendance_mark_correlation": round(corr, 3) if corr is not None else None,
        "students_requiring_improvement_count": int(len(needs_support)),
        "students_requiring_improvement_rule": "Average below 60 or attendance below 75%.",
        "cleaning": cleaning,
    }
    return summary, top, low


def save_charts(df: pd.DataFrame, summary: dict[str, Any], charts_dir: Path) -> None:
    """Render the five requested Matplotlib charts as PNG files."""
    charts_dir.mkdir(parents=True, exist_ok=True)
    plt.style.use("seaborn-v0_8-whitegrid")
    navy, blue, teal, coral = "#17324D", "#3A86A8", "#43AA8B", "#E76F51"

    averages = df[SUBJECTS].mean().sort_values()
    fig, ax = plt.subplots(figsize=(9, 5.2))
    bars = ax.barh(averages.index.str.replace("_", " "), averages.values, color=blue)
    ax.bar_label(bars, fmt="%.1f", padding=4, color=navy)
    ax.set(xlim=(0, 105), xlabel="Average mark (out of 100)", title="Average marks by subject")
    ax.set_axisbelow(True); fig.tight_layout(); fig.savefig(charts_dir / "subject_averages.png", dpi=160); plt.close(fig)

    grades = pd.Series(summary["grade_distribution"], dtype=int).reindex(GRADE_ORDER, fill_value=0)
    nonzero = grades[grades > 0]
    fig, ax = plt.subplots(figsize=(7.2, 5.5))
    palette = [navy, blue, teal, "#90BE6D", "#F4A261", coral]
    ax.pie(nonzero.values, labels=[f"{g} ({v})" for g, v in nonzero.items()], autopct="%1.1f%%",
           startangle=90, colors=palette[:len(nonzero)], textprops={"color": navy})
    ax.set_title("Grade distribution"); ax.axis("equal"); fig.tight_layout()
    fig.savefig(charts_dir / "grade_distribution.png", dpi=160); plt.close(fig)

    ordered = df.sort_values("Average_Mark")
    chosen = pd.concat([ordered.head(min(5, len(ordered))), ordered.tail(min(5, len(ordered)))]).drop_duplicates("Student_ID")
    colors = [coral if x < 50 else (teal if x >= 80 else blue) for x in chosen["Average_Mark"]]
    fig, ax = plt.subplots(figsize=(10, 5.5))
    bars = ax.bar(chosen["Student_ID"], chosen["Average_Mark"], color=colors)
    ax.axhline(50, color=coral, linestyle="--", linewidth=1.5, label="Pass threshold (50)")
    ax.set(ylabel="Average mark", ylim=(0, 105), title="Lowest and highest student averages")
    ax.tick_params(axis="x", rotation=45); ax.legend(frameon=False); ax.bar_label(bars, fmt="%.1f", padding=2, fontsize=8)
    fig.tight_layout(); fig.savefig(charts_dir / "student_performance.png", dpi=160); plt.close(fig)

    marks = df[SUBJECTS].to_numpy(dtype=float).ravel()
    fig, ax = plt.subplots(figsize=(8.5, 5.2))
    ax.hist(marks, bins=np.arange(0, 111, 5), color=blue, edgecolor="white")
    ax.set(xlim=(0, 105), xlabel="Mark", ylabel="Number of subject results", title="Distribution of subject marks")
    fig.tight_layout(); fig.savefig(charts_dir / "marks_distribution.png", dpi=160); plt.close(fig)

    fig, ax = plt.subplots(figsize=(8.5, 5.5))
    scatter = ax.scatter(df["Attendance_Pct"], df["Average_Mark"], c=df["Average_Mark"], cmap="viridis", alpha=.82, edgecolors="white", linewidths=.5)
    ax.set(xlim=(50, 102), ylim=(0, 105), xlabel="Attendance (%)", ylabel="Average mark", title="Attendance and academic performance")
    fig.colorbar(scatter, ax=ax, label="Average mark"); fig.tight_layout()
    fig.savefig(charts_dir / "attendance_vs_performance.png", dpi=160); plt.close(fig)


def write_report(summary: dict[str, Any], top: pd.DataFrame, low: pd.DataFrame,
                 needs_support: pd.DataFrame, output_path: Path) -> None:
    corr = summary["attendance_mark_correlation"]
    if corr is None:
        attendance_line = "The attendance-to-average correlation could not be computed for this cohort."
    else:
        strength = "moderate" if abs(corr) >= .4 else "weak"
        direction = "positive" if corr >= 0 else "negative"
        attendance_line = f"Attendance and average marks have a {strength} {direction} correlation (r = {corr:.3f}) in this synthetic cohort. Correlation does not establish causation."
    top_lines = "\n".join(f"- {r.Student_ID} ({r.Name}): {r.Average_Mark:.2f}, grade {r.Grade}" for r in top.itertuples())
    low_lines = "\n".join(f"- {r.Student_ID} ({r.Name}): {r.Average_Mark:.2f}, grade {r.Grade}" for r in low.itertuples())
    support_lines = "\n".join(
        f"- {r.Student_ID} ({r.Name}): average {r.Average_Mark:.2f}, grade {r.Grade}, attendance {r.Attendance_Pct:.1f}%"
        for r in needs_support.itertuples()
    ) or "- No records met the support-review rule."
    text = f"""# Analysis findings

> **Dataset note:** These results use a synthetic teaching dataset and do not describe real students.

## Class results

- Students after cleaning: {summary['student_count']}
- Class average: {summary['class_average']} / 100
- Median student average: {summary['class_median']} / 100
- Pass rate: {summary['pass_percentage']}% ({summary['pass_count']} students)
- Failure rate: {summary['failure_percentage']}% ({summary['fail_count']} students)
- Average attendance: {summary['attendance_average_pct']}%
- Students flagged for support: {summary['students_requiring_improvement_count']} (average below 60 or attendance below 75%)

## Subject and grade patterns

The strongest subject is **{summary['strongest_subject'].replace('_', ' ')}** at {summary['subject_averages'][summary['strongest_subject']]} / 100. The weakest is **{summary['weakest_subject'].replace('_', ' ')}** at {summary['subject_averages'][summary['weakest_subject']]} / 100. Subject averages: {', '.join(f'{k.replace("_", " ")} {v}' for k, v in summary['subject_averages'].items())}.

Grade counts: {', '.join(f'{g}: {n}' for g, n in summary['grade_distribution'].items())}.

## Attendance and marks

{attendance_line}

The correlation and descriptive summaries are exploratory signals for this sample, not evidence that attendance causes a change in marks.

## Students to review

The support flag is a simple screening rule, not a diagnosis. Educators should review individual context before acting.

{support_lines}

The full list is also saved in `students_requiring_improvement.csv`.

### Highest averages

{top_lines}

### Lowest averages

{low_lines}

## Cleaning record

The source had {summary['cleaning']['source_rows']} rows. The pipeline removed {summary['cleaning']['duplicate_rows_removed']} exact duplicate row(s) and corrected invalid numeric values by treating them as missing before median imputation. The cleaned output contains {summary['cleaning']['cleaned_rows']} students.
"""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(text, encoding="utf-8")


def run(input_path: Path, output_dir: Path) -> dict[str, Any]:
    """Run the full pipeline and write cleaned data, tabular results, report, and charts."""
    cleaned, cleaning = load_and_clean(input_path)
    summary, top, low = build_analysis(cleaned, cleaning)
    cleaned_dir = output_dir / "cleaned"
    results_dir = output_dir / "results"
    charts_dir = output_dir / "charts"
    cleaned_dir.mkdir(parents=True, exist_ok=True); results_dir.mkdir(parents=True, exist_ok=True)
    cleaned.to_csv(cleaned_dir / "student_performance_cleaned.csv", index=False, float_format="%.2f")
    subject_results = cleaned[SUBJECTS].mean().rename("Average_Mark").round(2).rename_axis("Subject").reset_index()
    subject_results.to_csv(results_dir / "subject_averages.csv", index=False)
    grade_table = pd.Series(summary["grade_distribution"], name="Student_Count").rename_axis("Grade").reset_index()
    grade_table.to_csv(results_dir / "grade_distribution.csv", index=False)
    cleaned[["Student_ID", "Name", "Class", "Average_Mark", "Grade", "Result", "Attendance_Pct", "Study_Hours_Per_Week"]].to_csv(
        results_dir / "student_performance.csv", index=False, float_format="%.2f")
    needs_support = cleaned.loc[(cleaned["Average_Mark"] < 60) | (cleaned["Attendance_Pct"] < 75),
                                ["Student_ID", "Name", "Class", "Average_Mark", "Grade", "Attendance_Pct", "Result"]]
    needs_support.to_csv(results_dir / "students_requiring_improvement.csv", index=False, float_format="%.2f")
    (results_dir / "analysis_summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    save_charts(cleaned, summary, charts_dir)
    write_report(summary, top, low, needs_support, results_dir / "analysis_report.md")
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Clean and analyze student academic-performance data.")
    parser.add_argument("--input", type=Path, default=Path("data/raw/student_performance.csv"), help="Input CSV path")
    parser.add_argument("--output-dir", type=Path, default=Path("output"), help="Directory for cleaned data, results, and charts")
    args = parser.parse_args()
    summary = run(args.input, args.output_dir)
    print(f"Analysis complete: {summary['student_count']} students; class average {summary['class_average']}; pass rate {summary['pass_percentage']}%.")
    audit = summary["cleaning"]
    print(f"Cleaning: removed {audit['duplicate_rows_removed']} duplicate row(s), corrected {sum(audit['invalid_values_replaced_with_missing'].values())} invalid numeric value(s), and imputed missing numeric fields.")
    cleaned = pd.read_csv(args.output_dir / "cleaned" / "student_performance_cleaned.csv")
    print("\nCleaned dataset:")
    print(cleaned.to_string(index=False))
    print(f"Results saved to: {args.output_dir.resolve()}")


if __name__ == "__main__":
    main()
