"""The list of students: search, edit, delete and export."""

import tkinter as tk
from datetime import date
from tkinter import filedialog, messagebox

from database import DatabaseError
from gui import theme
from gui.theme import px
from gui.widgets import Card, FlatButton, StudentTable
from utils.csv_export import export_students

COLUMNS = [
    ("student_id", "ID", 55),
    ("roll_number", "Roll No", 95),
    ("full_name", "Full Name", 170),
    ("department", "Department", 210),
    ("course", "Course", 80),
    ("semester", "Sem", 55),
    ("marks", "Marks", 70),
    ("percentage", "Percent", 85),
    ("grade", "Grade", 65),
    ("email", "Email", 200),
    ("phone", "Phone", 130),
    ("registration_date", "Registered", 110),
]


class StudentsPage(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=theme.BACKGROUND)
        self.app = app
        self.students = []  # the rows currently shown

        header = tk.Frame(self, bg=theme.BACKGROUND)
        header.pack(fill="x", padx=px(24), pady=(px(20), px(14)))
        tk.Label(header, text="Students", font=theme.FONT_TITLE,
                 bg=theme.BACKGROUND, fg=theme.TEXT).pack(side="left")
        FlatButton(header, "+ Add Student",
                   lambda: app.show_page("form")).pack(side="right")
        FlatButton(header, "Export CSV", self.export_csv,
                   "secondary").pack(side="right", padx=px(8))

        toolbar = tk.Frame(self, bg=theme.BACKGROUND)
        toolbar.pack(fill="x", padx=px(24), pady=(0, px(10)))
        tk.Label(toolbar, text="Search name or roll no:", font=theme.FONT,
                 bg=theme.BACKGROUND, fg=theme.MUTED).pack(side="left")
        self.search_text = tk.StringVar()
        search = tk.Entry(toolbar, textvariable=self.search_text, font=theme.FONT,
                          width=28, relief="flat", bg=theme.CARD, fg=theme.TEXT,
                          highlightthickness=1, highlightbackground=theme.BORDER,
                          highlightcolor=theme.PRIMARY, insertbackground=theme.TEXT)
        search.pack(side="left", padx=px(10), ipady=px(6))
        FlatButton(toolbar, "Clear", lambda: self.search_text.set(""),
                   "secondary").pack(side="left")
        FlatButton(toolbar, "Delete", self.delete_selected,
                   "danger").pack(side="right")
        FlatButton(toolbar, "Edit", self.edit_selected,
                   "secondary").pack(side="right", padx=px(8))

        # Pack the footer before the table so it is never squeezed out.
        self.count_label = tk.Label(self, font=theme.FONT_SMALL,
                                    bg=theme.BACKGROUND, fg=theme.MUTED)
        self.count_label.pack(side="bottom", anchor="w", padx=px(24), pady=(px(6), px(12)))

        card = Card(self)
        card.pack(fill="both", expand=True, padx=px(24))
        self.table = StudentTable(card, COLUMNS)
        self.table.pack(fill="both", expand=True, padx=1, pady=1)

        self.table.tree.bind("<Double-1>", self._on_double_click)
        self.table.tree.bind("<Return>", lambda event: self.edit_selected())
        self.table.tree.bind("<Delete>", lambda event: self.delete_selected())

        # Run refresh() every time the search text changes.
        self.search_text.trace_add("write", lambda *args: self.refresh())

    def refresh(self):
        try:
            self.students = self.app.database.search_students(self.search_text.get())
        except DatabaseError as error:
            self.app.show_message(str(error), "error")
            return

        self.table.show(self.students)
        count = len(self.students)
        word = "student" if count == 1 else "students"
        if count:
            text = f"Showing {count} {word}. Double-click a row to edit it."
        elif self.search_text.get().strip():
            text = "No student matches your search."
        else:
            text = "No students yet. Click '+ Add Student' to create the first one."
        self.count_label.config(text=text)

    def _selected_student(self):
        """Return the chosen Student, or show a message and return None."""
        student_id = self.table.selected_id()
        if student_id is None:
            self.app.show_message("Select a student in the table first.", "error")
            return None
        try:
            student = self.app.database.get_student(student_id)
        except DatabaseError as error:
            self.app.show_message(str(error), "error")
            return None
        if student is None:
            self.app.show_message("This student no longer exists.", "error")
            self.refresh()
        return student

    def _on_double_click(self, event):
        # Ignore double-clicks on the headings.
        if self.table.tree.identify_row(event.y):
            self.edit_selected()

    def edit_selected(self):
        student = self._selected_student()
        if student:
            self.app.show_page("form", student)

    def delete_selected(self):
        student = self._selected_student()
        if not student:
            return
        confirmed = messagebox.askyesno(
            "Delete student",
            f"Delete {student.full_name} ({student.roll_number})?\n\n"
            "This cannot be undone.",
            icon="warning", default="no", parent=self,
        )
        if not confirmed:
            return
        try:
            self.app.database.delete_student(student.student_id)
        except DatabaseError as error:
            self.app.show_message(str(error), "error")
        else:
            self.app.show_message(f"Deleted {student.full_name}.")
        self.refresh()

    def export_csv(self):
        if not self.students:
            self.app.show_message("There are no records to export.", "error")
            return
        path = filedialog.asksaveasfilename(
            parent=self, title="Export students", defaultextension=".csv",
            filetypes=[("CSV files", "*.csv")],
            initialfile=f"students_{date.today().isoformat()}.csv",
        )
        if not path:
            return  # the user pressed Cancel
        try:
            count = export_students(self.students, path)
        except PermissionError:
            self.app.show_message(
                "Cannot write the file. Close it in Excel and try again.", "error")
        except OSError as error:
            self.app.show_message(f"Export failed: {error}", "error")
        else:
            note = " (search results only)" if self.search_text.get().strip() else ""
            self.app.show_message(f"Exported {count} record(s){note} to {path}")
