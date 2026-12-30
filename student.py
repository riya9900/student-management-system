"""The Student class: what one student record looks like."""

from dataclasses import dataclass

from utils.grades import calculate_grade, calculate_percentage


@dataclass
class Student:
    """One student. @dataclass writes the __init__ method for us."""

    full_name: str
    roll_number: str
    email: str
    phone: str
    department: str
    course: str
    semester: int
    marks: float
    registration_date: str            # Stored as text: YYYY-MM-DD
    student_id: int | None = None     # None until the database assigns one

    @property
    def percentage(self):
        """Calculated from marks every time, so it can never be out of date."""
        return calculate_percentage(self.marks)

    @property
    def grade(self):
        return calculate_grade(self.percentage)

    @classmethod
    def from_row(cls, row):
        """Build a Student from one database row (a sqlite3.Row)."""
        return cls(**dict(row))
