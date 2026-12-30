"""Save student records to a CSV file (opens in Excel)."""

import csv

HEADERS = [
    "Student ID", "Full Name", "Roll Number", "Email", "Phone Number",
    "Department", "Course", "Semester", "Marks", "Percentage", "Grade",
    "Registration Date",
]


def _safe_cell(value):
    """Stop Excel from running typed text as a formula."""
    if isinstance(value, str) and value.startswith(("=", "+", "-", "@")):
        return "'" + value
    return value


def export_students(students, file_path):
    """Write the students to file_path and return how many were written."""
    # utf-8-sig adds a marker that helps Excel read non-English letters.
    # newline="" is required by the csv module (no blank lines on Windows).
    with open(file_path, "w", newline="", encoding="utf-8-sig") as file:
        writer = csv.writer(file)
        writer.writerow(HEADERS)
        for s in students:
            row = [
                s.student_id, s.full_name, s.roll_number, s.email, s.phone,
                s.department, s.course, s.semester, s.marks, s.percentage,
                s.grade, s.registration_date,
            ]
            writer.writerow([_safe_cell(value) for value in row])
    return len(students)
