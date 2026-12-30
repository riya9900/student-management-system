"""Percentage and grade calculations."""

from utils.constants import GRADE_SCALE, MAX_MARKS


def calculate_percentage(marks):
    return round(marks / MAX_MARKS * 100, 2)


def calculate_grade(percentage):
    for minimum, grade in GRADE_SCALE:
        if percentage >= minimum:
            return grade
    return GRADE_SCALE[-1][1]  # safety net: the lowest grade
