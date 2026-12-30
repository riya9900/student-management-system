"""Check what the user typed BEFORE it reaches the database."""

import re
import unicodedata
from datetime import date, datetime

from utils.constants import COURSES, DEPARTMENTS, MAX_MARKS, SEMESTERS

ROLL_PATTERN = re.compile(r"[A-Z0-9/-]{2,20}")
EMAIL_PATTERN = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}")
PHONE_PATTERN = re.compile(r"\+?[0-9]{10,15}")


def _is_name_character(character):
    # Unicode categories starting with L are letters, M are accent marks.
    return character in " .'-" or unicodedata.category(character)[0] in "LM"


def validate_student_form(form):
    """Check a dictionary of raw text from the form.

    Returns two dictionaries: (cleaned_values, errors).
    If errors is empty, cleaned_values is safe to save.
    """
    values = {key: value.strip() for key, value in form.items()}
    errors = {}

    name = " ".join(values["full_name"].split())  # remove double spaces
    values["full_name"] = name
    if len(name) < 2 or len(name) > 60:
        errors["full_name"] = "Enter a name of 2 to 60 characters."
    elif not all(_is_name_character(character) for character in name):
        errors["full_name"] = "Use only letters, spaces, . ' and -"

    values["roll_number"] = values["roll_number"].upper()
    if not ROLL_PATTERN.fullmatch(values["roll_number"]):
        errors["roll_number"] = "Use 2-20 letters, digits, / or -"

    values["email"] = values["email"].lower()
    if not EMAIL_PATTERN.fullmatch(values["email"]):
        errors["email"] = "Enter a valid email, like name@college.edu"

    values["phone"] = values["phone"].replace(" ", "").replace("-", "")
    if not PHONE_PATTERN.fullmatch(values["phone"]):
        errors["phone"] = "Enter 10 to 15 digits (+ allowed at the start)."

    if values["department"] not in DEPARTMENTS:
        errors["department"] = "Choose a department."
    if values["course"] not in COURSES:
        errors["course"] = "Choose a course."

    if values["semester"] in SEMESTERS:
        values["semester"] = int(values["semester"])
    else:
        errors["semester"] = "Choose a semester."

    try:
        marks = float(values["marks"])
        # "not (a <= x <= b)" also rejects the odd value float("nan").
        if not 0 <= marks <= MAX_MARKS:
            errors["marks"] = f"Marks must be between 0 and {MAX_MARKS}."
        values["marks"] = round(marks, 2)
    except ValueError:
        errors["marks"] = "Marks must be a number."

    try:
        day = datetime.strptime(values["registration_date"], "%Y-%m-%d").date()
        if day > date.today():
            errors["registration_date"] = "The date cannot be in the future."
        values["registration_date"] = day.isoformat()
    except ValueError:
        errors["registration_date"] = "Use the format YYYY-MM-DD."

    return values, errors
