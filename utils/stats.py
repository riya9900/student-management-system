"""Numbers shown on the dashboard."""

from utils.constants import GRADE_SCALE, PASS_PERCENTAGE


def calculate_statistics(students):
    """Take a list of Student objects and return a dictionary of results."""
    total = len(students)

    grade_counts = {grade: 0 for _, grade in GRADE_SCALE}
    department_counts = {}
    for student in students:
        grade_counts[student.grade] += 1
        department_counts[student.department] = (
            department_counts.get(student.department, 0) + 1
        )

    statistics = {
        "total": total,
        "average_marks": 0,
        "average_percentage": 0,
        "pass_rate": 0,
        "top_student": None,
        "grade_counts": grade_counts,
        # Biggest department first.
        "department_counts": dict(
            sorted(department_counts.items(), key=lambda item: item[1], reverse=True)
        ),
    }

    if total:  # avoid dividing by zero when there are no students
        passed = sum(1 for s in students if s.percentage >= PASS_PERCENTAGE)
        statistics["average_marks"] = sum(s.marks for s in students) / total
        statistics["average_percentage"] = sum(s.percentage for s in students) / total
        statistics["pass_rate"] = passed / total * 100
        statistics["top_student"] = max(students, key=lambda s: s.marks)

    return statistics
