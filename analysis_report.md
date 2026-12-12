# Analysis findings

> **Dataset note:** These results use a synthetic teaching dataset and do not describe real students.

## Class results

- Students after cleaning: 60
- Class average: 71.03 / 100
- Median student average: 71.6 / 100
- Pass rate: 96.67% (58 students)
- Failure rate: 3.33% (2 students)
- Average attendance: 88.98%
- Students flagged for support: 13 (average below 60 or attendance below 75%)

## Subject and grade patterns

The strongest subject is **Computer Science** at 74.03 / 100. The weakest is **History** at 67.28 / 100. Subject averages: Computer Science 74.03, English 73.28, Science 71.32, Mathematics 69.23, History 67.28.

Grade counts: A: 3, B: 13, C: 19, D: 15, E: 8, F: 2.

## Attendance and marks

Attendance and average marks have a weak positive correlation (r = 0.179) in this synthetic cohort. Correlation does not establish causation.

The correlation and descriptive summaries are exploratory signals for this sample, not evidence that attendance causes a change in marks.

## Students to review

The support flag is a simple screening rule, not a diagnosis. Educators should review individual context before acting.

- S006 (Student 006): average 50.80, grade E, attendance 80.3%
- S010 (Student 010): average 52.80, grade E, attendance 58.0%
- S018 (Student 018): average 41.20, grade F, attendance 92.9%
- S026 (Student 026): average 65.00, grade D, attendance 73.1%
- S028 (Student 028): average 74.40, grade C, attendance 72.3%
- S030 (Student 030): average 59.60, grade E, attendance 89.9%
- S039 (Student 039): average 48.60, grade F, attendance 82.6%
- S042 (Student 042): average 52.40, grade E, attendance 100.0%
- S043 (Student 043): average 71.40, grade C, attendance 73.0%
- S044 (Student 044): average 56.40, grade E, attendance 76.5%
- S050 (Student 050): average 56.40, grade E, attendance 82.8%
- S051 (Student 051): average 53.00, grade E, attendance 89.9%
- S052 (Student 052): average 50.00, grade E, attendance 89.7%

The full list is also saved in `students_requiring_improvement.csv`.

### Highest averages

- S008 (Student 008): 93.80, grade A
- S020 (Student 020): 91.00, grade A
- S036 (Student 036): 90.20, grade A
- S004 (Student 004): 85.00, grade B
- S059 (Student 059): 84.80, grade B

### Lowest averages

- S018 (Student 018): 41.20, grade F
- S039 (Student 039): 48.60, grade F
- S052 (Student 052): 50.00, grade E
- S006 (Student 006): 50.80, grade E
- S042 (Student 042): 52.40, grade E

## Cleaning record

The source had 61 rows. The pipeline removed 1 exact duplicate row(s) and corrected invalid numeric values by treating them as missing before median imputation. The cleaned output contains 60 students.
