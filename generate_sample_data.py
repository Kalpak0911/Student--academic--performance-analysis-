"""Regenerate the fictional teaching dataset used by this project.

The data are synthetic and must not be treated as real student records.
"""
import csv
import random
from pathlib import Path

SUBJECTS = ["Mathematics", "Science", "English", "History", "Computer_Science"]
HEADERS = ["Student_ID", "Name", "Class", *SUBJECTS, "Attendance_Pct", "Study_Hours_Per_Week"]
SEED = 20261212
OUTPUT = Path(__file__).resolve().parents[1] / "data" / "raw" / "student_performance.csv"


def main() -> None:
    rng = random.Random(SEED)
    rows = []
    for i in range(1, 61):
        ability = rng.gauss(70, 12)
        attendance = max(55, min(100, round(rng.gauss(89, 8), 1)))
        study_hours = max(1, min(25, round(rng.gauss(8, 3), 1)))
        subject_adjustments = [-2, 1, 2, -3, 4]
        marks = []
        for adjustment in subject_adjustments:
            mark = round(max(20, min(100, ability + adjustment + 0.45 * (study_hours - 8)
                                   + 0.18 * (attendance - 89) + rng.gauss(0, 9))))
            marks.append(mark)
        rows.append([f"S{i:03d}", f"Student {i:03d}", f"Grade {9 + (i % 4)}",
                     *marks, attendance, study_hours])

    # Deliberately include blanks and out-of-range values to test cleaning.
    for row_index, column in [(3, "Mathematics"), (11, "English"), (23, "Science"),
                              (37, "Computer_Science"), (46, "Attendance_Pct")]:
        rows[row_index][HEADERS.index(column)] = ""
    rows[18][HEADERS.index("History")] = 108
    rows[29][HEADERS.index("Attendance_Pct")] = 135
    rows.append(rows[7].copy())  # exact duplicate row

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.writer(csv_file)
        writer.writerow(HEADERS)
        writer.writerows(rows)
    print(f"Wrote {len(rows)} synthetic records to {OUTPUT}")


if __name__ == "__main__":
    main()
