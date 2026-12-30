"""One form used for both adding and editing a student."""

import tkinter as tk
from datetime import date
from tkinter import ttk

from database import DatabaseError, DuplicateRollNumberError
from gui import theme
from gui.theme import px
from gui.widgets import Card, FlatButton, ScrollableFrame
from student import Student
from utils.constants import COURSES, DEPARTMENTS, MAX_MARKS, SEMESTERS
from utils.grades import calculate_grade, calculate_percentage
from utils.validators import validate_student_form

# (key, label, dropdown choices or None for a text box)
FIELDS = [
    ("full_name", "Full Name", None),
    ("roll_number", "Roll Number", None),
    ("email", "Email", None),
    ("phone", "Phone Number", None),
    ("department", "Department", DEPARTMENTS),
    ("course", "Course", COURSES),
    ("semester", "Semester", SEMESTERS),
    ("marks", f"Marks (out of {MAX_MARKS})", None),
    ("registration_date", "Registration Date (YYYY-MM-DD)", None),
]


class StudentFormPage(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=theme.BACKGROUND)
        self.app = app
        self.student_id = None  # None means "adding a new student"
        self.variables = {}     # key -> StringVar holding the typed text
        self.inputs = {}        # key -> the Entry or Combobox
        self.error_labels = {}  # key -> red text under the input

        self.scroller = ScrollableFrame(self)
        self.scroller.pack(fill="both", expand=True)
        page = self.scroller.body

        self.title_label = tk.Label(page, font=theme.FONT_TITLE,
                                    bg=theme.BACKGROUND, fg=theme.TEXT)
        self.title_label.pack(anchor="w", padx=px(24), pady=(px(20), px(2)))
        self.subtitle_label = tk.Label(page, font=theme.FONT,
                                       bg=theme.BACKGROUND, fg=theme.MUTED)
        self.subtitle_label.pack(anchor="w", padx=px(24), pady=(0, px(12)))

        card = Card(page)
        card.pack(fill="x", padx=px(24), pady=(0, px(20)))
        grid = tk.Frame(card, bg=theme.CARD)
        grid.pack(fill="x", padx=px(12), pady=px(12))
        grid.grid_columnconfigure(0, weight=1, uniform="form")
        grid.grid_columnconfigure(1, weight=1, uniform="form")

        # Two fields per row.
        for index, (key, label, choices) in enumerate(FIELDS):
            cell = tk.Frame(grid, bg=theme.CARD)
            cell.grid(row=index // 2, column=index % 2, sticky="ew", padx=px(10))
            self._build_field(cell, key, label, choices)

        self.preview_label = tk.Label(grid, font=theme.FONT_BOLD, bg=theme.CARD,
                                      fg=theme.PRIMARY)
        self.preview_label.grid(row=4, column=1, sticky="w", padx=px(10))
        self.variables["marks"].trace_add("write", lambda *args: self._update_preview())

        buttons = tk.Frame(card, bg=theme.CARD)
        buttons.pack(fill="x", padx=px(22), pady=(0, px(18)))
        self.save_button = FlatButton(buttons, "Save Student", self.save)
        self.save_button.pack(side="left")
        FlatButton(buttons, "Reset", self.reset, "secondary").pack(side="left", padx=px(8))
        FlatButton(buttons, "Cancel", lambda: app.show_page("students"),
                   "secondary").pack(side="left")

        self.original = None  # the student being edited

    def _build_field(self, cell, key, label, choices):
        tk.Label(cell, text=label, font=theme.FONT_BOLD, bg=theme.CARD,
                 fg=theme.TEXT).pack(anchor="w")
        variable = tk.StringVar()
        if choices:
            widget = ttk.Combobox(cell, textvariable=variable, values=choices,
                                  state="readonly", font=theme.FONT)
            widget.pack(fill="x", pady=(px(3), 0))
        else:
            widget = tk.Entry(cell, textvariable=variable, font=theme.FONT,
                              relief="flat", bg=theme.CARD, fg=theme.TEXT,
                              highlightthickness=1, highlightbackground=theme.BORDER,
                              highlightcolor=theme.PRIMARY, insertbackground=theme.TEXT)
            widget.pack(fill="x", pady=(px(3), 0), ipady=px(6))
            widget.bind("<Return>", lambda event: self.save())
        error = tk.Label(cell, font=theme.FONT_SMALL, bg=theme.CARD, fg=theme.DANGER)
        error.pack(anchor="w")
        self.variables[key] = variable
        self.inputs[key] = widget
        self.error_labels[key] = error

    def load(self, student=None):
        """Empty the form (add mode) or fill it with a student (edit mode)."""
        self.original = student
        self.student_id = student.student_id if student else None
        for key, variable in self.variables.items():
            if student:
                value = getattr(student, key)
                variable.set(f"{value:g}" if key == "marks" else str(value))
            elif key == "registration_date":
                variable.set(date.today().isoformat())
            else:
                variable.set("")
        self._clear_errors()

        if student:
            self.title_label.config(text="Edit Student")
            self.subtitle_label.config(text=f"Student ID {student.student_id}")
            self.save_button.config(text="Update Student")
        else:
            self.title_label.config(text="Add Student")
            self.subtitle_label.config(
                text="All fields are required. The Student ID is created automatically.")
            self.save_button.config(text="Save Student")
        self.scroller.scroll_to_top()
        self.inputs["full_name"].focus_set()

    def reset(self):
        """Undo typing: back to empty, or back to the saved values."""
        self.load(self.original)

    def _clear_errors(self):
        for label in self.error_labels.values():
            label.config(text="")

    def _update_preview(self):
        """Show percentage and grade while the marks are being typed."""
        try:
            marks = float(self.variables["marks"].get())
        except ValueError:
            marks = -1
        if 0 <= marks <= MAX_MARKS:
            percentage = calculate_percentage(marks)
            text = f"Percentage: {percentage:.2f}%     Grade: {calculate_grade(percentage)}"
        else:
            text = "Percentage and grade appear here."
        self.preview_label.config(text=text)

    def save(self):
        self._clear_errors()
        form = {key: variable.get() for key, variable in self.variables.items()}
        values, errors = validate_student_form(form)

        if errors:
            for key, message in errors.items():
                self.error_labels[key].config(text=message)
            self.app.show_message("Please fix the fields marked in red.", "error")
            return

        student = Student(student_id=self.student_id, **values)
        try:
            if self.student_id is None:
                self.app.database.add_student(student)
                action = "added"
            else:
                self.app.database.update_student(student)
                action = "updated"
        except DuplicateRollNumberError as error:
            self.error_labels["roll_number"].config(text=str(error))
            self.app.show_message(str(error), "error")
        except DatabaseError as error:
            self.app.show_message(str(error), "error")
        else:  # runs only when no error happened
            self.app.show_page("students")
            self.app.show_message(f"{student.full_name} was {action} successfully.")
