"""Fixed values used in many places. Change them here, once."""

import sys 
from pathlib import Path

APP_NAME = "EduManage"
APP_SUBTITLE = "Student Management System"

# Built from this file's location, so the app works from any folder.
if getattr(sys, "frozen", False):
    PROJECT_ROOT = Path(sys.executable).parent
else:
    PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATABASE_PATH = PROJECT_ROOT / "data" / "students.db"

DEPARTMENTS = [
    "Artificial Intelligence & ML",
    "Computer Science",
    "Information Technology",
    "Electronics",
    "Electrical Engineering",
    "Mechanical Engineering",
    "Civil Engineering",
    "Business Administration",
]

COURSES = ["B.Tech", "M.Tech", "BCA", "MCA", "BBA", "MBA", "B.Sc", "M.Sc"]

SEMESTERS = ["1", "2", "3", "4", "5", "6", "7", "8"]

MAX_MARKS = 500  # total marks, for example 5 subjects x 100

# (minimum percentage, grade). Must stay ordered from highest to lowest.
GRADE_SCALE = [
    (90, "A+"),
    (80, "A"),
    (70, "B"),
    (60, "C"),
    (50, "D"),
    (40, "E"),
    (0, "F"),
]

PASS_PERCENTAGE = 40
