"""Automatic checks for the non-window code.

Run:  python -m unittest -v
"""

import csv
import tempfile
import unittest
from pathlib import Path

from database import DuplicateRollNumberError, StudentDatabase, StudentNotFoundError
from student import Student
from utils.csv_export import export_students
from utils.grades import calculate_grade, calculate_percentage
from utils.stats import calculate_statistics
from utils.validators import validate_student_form

GOOD_FORM = {
    "full_name": "  Asha   Rao ", "roll_number": "ai-101", "email": "ASHA@Example.com",
    "phone": "98765 43210", "department": "Computer Science", "course": "B.Tech",
    "semester": "5", "marks": "450", "registration_date": "2025-07-01",
}


def make_student(**changes):
    values, errors = validate_student_form(GOOD_FORM)
    assert not errors
    values.update(changes)
    return Student(**values)


class ValidationTests(unittest.TestCase):
    def test_good_input_is_cleaned(self):
        values, errors = validate_student_form(GOOD_FORM)
        self.assertEqual(errors, {})
        self.assertEqual(values["full_name"], "Asha Rao")
        self.assertEqual(values["roll_number"], "AI-101")
        self.assertEqual(values["email"], "asha@example.com")
        self.assertEqual(values["phone"], "9876543210")

    def test_empty_form_marks_every_field(self):
        _, errors = validate_student_form({key: "" for key in GOOD_FORM})
        self.assertEqual(set(errors), set(GOOD_FORM))

    def test_bad_values_are_rejected(self):
        bad = {
            "full_name": ["R2D2", "A"], "email": ["a@b", "a b@c.com"],
            "phone": ["12345", "phone12345"],
            "marks": ["-1", "501", "abc", "nan", "inf"],
            "registration_date": ["01-07-2025", "2025-02-30", "2999-01-01"],
        }
        for field, examples in bad.items():
            for example in examples:
                with self.subTest(field=field, value=example):
                    _, errors = validate_student_form({**GOOD_FORM, field: example})
                    self.assertIn(field, errors)


class GradeTests(unittest.TestCase):
    def test_percentage_and_grade_boundaries(self):
        self.assertEqual(calculate_percentage(450), 90)
        for percentage, grade in [(100, "A+"), (90, "A+"), (89.99, "A"), (70, "B"),
                                  (60, "C"), (50, "D"), (40, "E"), (39.99, "F"), (0, "F")]:
            self.assertEqual(calculate_grade(percentage), grade)


class DatabaseTests(unittest.TestCase):
    def setUp(self):  # a fresh, temporary database for every test
        self.folder = tempfile.TemporaryDirectory()
        self.database = StudentDatabase(Path(self.folder.name) / "test.db")

    def tearDown(self):
        self.folder.cleanup()

    def test_add_read_update_delete(self):
        new_id = self.database.add_student(make_student())
        saved = self.database.get_student(new_id)
        self.assertEqual((saved.full_name, saved.grade), ("Asha Rao", "A+"))

        saved.marks = 200
        self.database.update_student(saved)
        self.assertEqual(self.database.get_student(new_id).grade, "E")

        self.database.delete_student(new_id)
        self.assertIsNone(self.database.get_student(new_id))
        with self.assertRaises(StudentNotFoundError):
            self.database.delete_student(new_id)
        with self.assertRaises(StudentNotFoundError):
            self.database.update_student(saved)

    def test_duplicate_roll_numbers_are_blocked(self):
        self.database.add_student(make_student())
        with self.assertRaises(DuplicateRollNumberError):
            self.database.add_student(make_student(roll_number="ai-101"))
        other = self.database.add_student(make_student(roll_number="AI-102"))
        student = self.database.get_student(other)
        student.roll_number = "AI-101"
        with self.assertRaises(DuplicateRollNumberError):
            self.database.update_student(student)

    def test_search(self):
        self.database.add_student(make_student())
        self.database.add_student(make_student(full_name="Ravi Kumar", roll_number="CS-7"))
        self.assertEqual(len(self.database.search_students("asha")), 1)
        self.assertEqual(len(self.database.search_students("cs-")), 1)
        self.assertEqual(len(self.database.search_students("")), 2)
        for dangerous in ["%", "_", "' OR 1=1 --", "\\"]:
            self.assertEqual(self.database.search_students(dangerous), [])

    def test_data_is_still_there_after_reopening(self):
        self.database.add_student(make_student())
        reopened = StudentDatabase(self.database.database_path)
        self.assertEqual(len(reopened.get_all_students()), 1)


class ReportTests(unittest.TestCase):
    def test_statistics(self):
        self.assertEqual(calculate_statistics([])["total"], 0)
        stats = calculate_statistics([make_student(marks=400), make_student(marks=100)])
        self.assertEqual(stats["average_marks"], 250)
        self.assertEqual(stats["pass_rate"], 50)
        self.assertEqual(stats["top_student"].marks, 400)

    def test_csv_export(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "students.csv"
            export_students([make_student(phone="+919876543210")], path)
            with open(path, newline="", encoding="utf-8-sig") as file:
                rows = list(csv.reader(file))
        self.assertEqual(rows[1][1], "Asha Rao")
        self.assertEqual(rows[1][4], "'+919876543210")


if __name__ == "__main__":
    unittest.main()
