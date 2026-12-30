"""All communication with SQLite lives in this file.

No other file contains SQL. The screens call these methods instead.
"""

import sqlite3
from contextlib import contextmanager
from pathlib import Path

from student import Student


class DatabaseError(Exception):
    """Something went wrong while reading or writing the database."""


class DuplicateRollNumberError(DatabaseError):
    """Another student already has this roll number."""


class StudentNotFoundError(DatabaseError):
    """The student we tried to change no longer exists."""


class StudentDatabase:
    """Create, read, update and delete student records."""

    def __init__(self, database_path):
        self.database_path = Path(database_path)
        try:
            self.database_path.parent.mkdir(parents=True, exist_ok=True)
        except OSError as error:
            raise DatabaseError(f"Cannot create the data folder: {error}") from error
        self.create_table()

    @contextmanager
    def _connect(self):
        """Open a connection, save the changes, and ALWAYS close it.

        Used like this:  with self._connect() as connection:
        """
        connection = None
        try:
            connection = sqlite3.connect(self.database_path)
            connection.row_factory = sqlite3.Row  # read columns by name
            yield connection                      # the "with" block runs here
            connection.commit()                   # reached only if no error
        except sqlite3.IntegrityError as error:
            if "roll_number" in str(error):
                raise DuplicateRollNumberError(
                    "A student with this roll number already exists."
                ) from error
            raise DatabaseError(f"The record breaks a database rule: {error}") from error
        except sqlite3.Error as error:
            raise DatabaseError(f"Database problem: {error}") from error
        finally:
            if connection is not None:
                connection.close()  # closing without commit undoes changes

    def create_table(self):
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS students (
                    student_id        INTEGER PRIMARY KEY AUTOINCREMENT,
                    full_name         TEXT    NOT NULL,
                    roll_number       TEXT    NOT NULL UNIQUE COLLATE NOCASE,
                    email             TEXT    NOT NULL,
                    phone             TEXT    NOT NULL,
                    department        TEXT    NOT NULL,
                    course            TEXT    NOT NULL,
                    semester          INTEGER NOT NULL CHECK (semester BETWEEN 1 AND 8),
                    marks             REAL    NOT NULL CHECK (marks >= 0),
                    registration_date TEXT    NOT NULL
                )
                """
            )

    # ----- Create -----
    def add_student(self, student):
        """Insert a new student and return the new Student ID."""
        with self._connect() as connection:
            # Each ? is filled safely by SQLite. Never build SQL with f-strings
            # from user input: that allows "SQL injection" attacks.
            cursor = connection.execute(
                """
                INSERT INTO students (full_name, roll_number, email, phone,
                    department, course, semester, marks, registration_date)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                self._values(student),
            )
            return cursor.lastrowid

    # ----- Read -----
    def get_all_students(self):
        with self._connect() as connection:
            rows = connection.execute(
                "SELECT * FROM students ORDER BY student_id DESC"
            ).fetchall()
        return [Student.from_row(row) for row in rows]

    def get_student(self, student_id):
        """Return one Student, or None if the ID does not exist."""
        with self._connect() as connection:
            row = connection.execute(
                "SELECT * FROM students WHERE student_id = ?", (student_id,)
            ).fetchone()
        return Student.from_row(row) if row else None

    def search_students(self, text):
        """Find students whose name or roll number contains the text."""
        text = text.strip()
        if not text:
            return self.get_all_students()

        # % and _ are wildcards in LIKE, so treat typed ones as normal letters.
        safe = text.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
        pattern = f"%{safe}%"  # % means "anything before or after"

        with self._connect() as connection:
            rows = connection.execute(
                """
                SELECT * FROM students
                WHERE full_name LIKE ? ESCAPE '\\'
                   OR roll_number LIKE ? ESCAPE '\\'
                ORDER BY student_id DESC
                """,
                (pattern, pattern),
            ).fetchall()
        return [Student.from_row(row) for row in rows]

    # ----- Update -----
    def update_student(self, student):
        with self._connect() as connection:
            cursor = connection.execute(
                """
                UPDATE students SET full_name = ?, roll_number = ?, email = ?,
                    phone = ?, department = ?, course = ?, semester = ?,
                    marks = ?, registration_date = ?
                WHERE student_id = ?
                """,
                self._values(student) + (student.student_id,),
            )
            if cursor.rowcount == 0:
                raise StudentNotFoundError("This student no longer exists.")

    # ----- Delete -----
    def delete_student(self, student_id):
        with self._connect() as connection:
            cursor = connection.execute(
                "DELETE FROM students WHERE student_id = ?", (student_id,)
            )
            if cursor.rowcount == 0:
                raise StudentNotFoundError("This student no longer exists.")

    @staticmethod
    def _values(student):
        """The column values in the same order as the SQL above."""
        return (
            student.full_name, student.roll_number, student.email,
            student.phone, student.department, student.course,
            student.semester, student.marks, student.registration_date,
        )
