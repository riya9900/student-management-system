# Learning Guide: Understand Your Student Management System

Read this with the code open beside it. Do not try to finish it in one sitting.

**Suggested order:** sections 1-4, then run the app, then read the files in this order:
`constants.py` → `grades.py` → `student.py` → `database.py` → `validators.py` → the `gui` folder.

---

## 0. Ten words you need first

| Word | Meaning | Real-world example |
|---|---|---|
| Variable | A name for a value | A labelled box |
| Function | Named steps you can run again | A recipe |
| Parameter / argument | The input a function expects / the value you give | "sugar" in the recipe / the actual 2 spoons |
| Return value | What a function gives back | The finished dish |
| Class | A blueprint | A blank admission form |
| Object | One thing made from a class | Asha's filled-in form |
| Attribute | A variable inside an object | The name written on that form |
| Method | A function inside a class | Something that can be done with the form |
| Module | One `.py` file | One chapter of a book |
| Exception | An error Python "raises" | A fire alarm |

In code, `self` means "this particular object". `self.database` is *this app's* database.

---

## A. What problem does this solve?

A small college keeps student details in paper registers or scattered Excel files. That causes duplicate roll numbers, typing mistakes, slow searching and manual grade calculation. This app keeps one checked list, finds anyone instantly and calculates grades itself.

## B and C. The technologies and why we chose them

| Technology | What it does | Why this one | Example |
|---|---|---|---|
| **Python** | The language that holds the rules | Reads almost like English; also the main language of AI & ML | The office clerk |
| **Tkinter** | Draws windows, buttons, text boxes | Comes with Python | The reception counter |
| **SQLite** | Stores data in one file, using SQL | No server to install; comes with Python | A filing cabinet |
| **csv** | Writes plain table files | Excel opens them | A photocopy to hand out |

Limits: Tkinter is for desktop apps, not websites. SQLite suits one computer or light use, not hundreds of people writing at once.

---

## D. Folder structure and every file

The project is split into three **layers**:

```
gui/        →  what you SEE        (screens)
utils/      →  the RULES           (checking, grading, counting)
database.py →  the STORAGE         (SQL)
```

| File | Its one job |
|---|---|
| `main.py` | Creates the database object and the window, then starts the app |
| `student.py` | Describes one student |
| `database.py` | The only file that contains SQL |
| `seed_demo_data.py` | Adds 12 made-up students to an empty database |
| `requirements.txt` | Lists extra packages (there are none) |
| `README.md` | The project's front page on GitHub |
| `.gitignore` | Files Git must not upload, including your database and CSV files |
| `gui/__init__.py` | Marks `gui` as a package so `from gui import ...` works |
| `gui/app.py` | Main window, sidebar, message bar, page switching |
| `gui/dashboard_page.py` | Dashboard screen |
| `gui/students_page.py` | Table, search, edit, delete, export |
| `gui/student_form.py` | Add and edit form |
| `gui/widgets.py` | Reusable pieces |
| `gui/theme.py` | Colours, fonts, table styles |
| `utils/__init__.py` | Marks `utils` as a package |
| `utils/constants.py` | Values that rarely change |
| `utils/validators.py` | Checks typed input |
| `utils/grades.py` | Percentage and grade |
| `utils/stats.py` | Dashboard numbers |
| `utils/csv_export.py` | CSV writing |
| `tests/__init__.py` | Empty; lets Python find the tests |
| `tests/test_app.py` | Automatic checks |
| `data/.gitkeep` | Empty file so Git keeps the folder; `students.db` appears here |
| `assets/screenshots/.gitkeep` | Same idea, for screenshots |
| `docs/` | This guide and your assignments |

`__pycache__` folders appear after running. Python makes them to start faster. Ignore them.

---

## E. Every important class, function, variable and method

### `utils/constants.py`
Names in CAPITALS are **constants**: values we agree not to change while the app runs.

- `APP_NAME`, `APP_SUBTITLE`: text in the title and sidebar.
- `PROJECT_ROOT`: the project folder. `__file__` is this file's path; `.parent.parent` goes up two levels. So the app works even if you move the folder.
- `DATABASE_PATH`: `data/students.db`.
- `DEPARTMENTS`, `COURSES`, `SEMESTERS`: lists shown in the dropdowns.
- `MAX_MARKS`: 500.
- `GRADE_SCALE`: a list of tuples `(minimum percentage, grade)`, highest first.
- `PASS_PERCENTAGE`: 40.

### `utils/grades.py`
- `calculate_percentage(marks)`: `marks / 500 * 100`, rounded to 2 places. 450 → 90.0.
- `calculate_grade(percentage)`: walks down `GRADE_SCALE` and returns the first grade whose minimum you reach. That is why the order matters.

### `student.py`
- `Student`: a class for one record. `@dataclass` is a **decorator** (an add-on) that writes `__init__` for you, so `Student(full_name="Asha", ...)` just works.
- Attributes: `full_name`, `roll_number`, `email`, `phone`, `department`, `course`, `semester` (whole number), `marks` (decimal), `registration_date` (text), `student_id`.
- `int | None = None` means "a number, or nothing yet". New students have no ID until the database gives one.
- `percentage`, `grade`: `@property` lets you write `student.grade` without brackets. They are **calculated, not stored**, so they can never disagree with the marks.
- `from_row(cls, row)`: a `@classmethod` (belongs to the class). `dict(row)` turns a database row into a dictionary and `**` spreads it into arguments. Column names must therefore match attribute names.

### `database.py`
Error classes (**inheritance**: each is a more specific kind of the one above):
- `DatabaseError(Exception)`: any storage problem.
- `DuplicateRollNumberError(DatabaseError)`
- `StudentNotFoundError(DatabaseError)`

`StudentDatabase`:
- `__init__(database_path)`: remembers the path, creates the folder, creates the table.
- `database_path`: attribute holding the file location.
- `_connect()`: opens a connection, lends it to a `with` block (`yield`), saves with `commit()`, always closes in `finally`, and converts SQLite errors into our errors. The leading `_` means "for use inside this class".
- `create_table()`: makes the `students` table only if missing. `PRIMARY KEY AUTOINCREMENT` creates IDs; `UNIQUE COLLATE NOCASE` blocks duplicate roll numbers ignoring case; `CHECK` is a second line of defence.
- `add_student(student)`: `INSERT`; returns the new ID (`cursor.lastrowid`).
- `get_all_students()`: `SELECT`, newest first; returns a list of `Student`.
- `get_student(student_id)`: one `Student` or `None`.
- `search_students(text)`: see section G.
- `update_student(student)`: `UPDATE ... WHERE student_id = ?`.
- `delete_student(student_id)`: `DELETE ... WHERE student_id = ?`.
- `_values(student)`: a tuple of values in SQL order. `@staticmethod` means it needs no `self`.
- Common variables: `connection` (the open link to the file), `cursor` (the result of running SQL), `row` / `rows` (one line / many lines of results). `cursor.rowcount` is how many rows changed; 0 means nobody matched.

### `utils/validators.py`
- `ROLL_PATTERN`, `EMAIL_PATTERN`, `PHONE_PATTERN`: **regular expressions**, which describe the shape of valid text. `PHONE_PATTERN` means "optional +, then 10 to 15 digits".
- `_is_name_character(character)`: `True` for letters, accent marks, space, `.`, `'`, `-`.
- `validate_student_form(form)`: takes a dictionary of raw text, returns **two** dictionaries: `values` (cleaned) and `errors` (field → message). It strips spaces, upper-cases the roll number, lower-cases the email, converts `semester` to `int` and `marks` to `float`, and checks the date.

### `utils/stats.py`
- `calculate_statistics(students)`: returns a dictionary with `total`, `average_marks`, `average_percentage`, `pass_rate`, `top_student`, `grade_counts`, `department_counts`. The `if total:` check avoids dividing by zero.

### `utils/csv_export.py`
- `HEADERS`: the first row of the file.
- `_safe_cell(value)`: adds `'` before text starting with `= + - @`, so Excel does not run it as a formula. A phone typed with `+` will show that `'`.
- `export_students(students, file_path)`: writes the file and returns the count. `with open(...)` closes it automatically.

### `gui/theme.py`
- Colour and font constants (`PRIMARY`, `CARD`, `FONT_TITLE`, ...).
- `_scale`, `set_scale(root)`, `px(pixels)`: Windows may zoom to 125% or 150%. `px()` enlarges sizes to match.
- `apply_styles(root)`: styles the table, dropdowns and scrollbars, and stops the mouse wheel changing dropdown values.

### `gui/widgets.py`
A **widget** is anything on screen.
- `BUTTON_COLOURS`: dictionary of button styles.
- `FlatButton(tk.Button)`: inherits a normal button, adds colours and a hover effect. `super().__init__` runs the parent class's setup first. `command` is the function to run on click.
- `Card`: white bordered box with an optional title.
- `StatCard(Card)`: dashboard number box. `set(value, note)` updates it.
- `BarChart(tk.Canvas)`: draws bars. `set_data(dict)` stores data; `draw()` clears and redraws, scaling each bar against the largest value.
- `ScrollableFrame`: a scrolling page. Put content in `body`. `scroll(steps)`, `scroll_to_top()`.
- `StudentTable`: wraps `ttk.Treeview`. `keys` are the attribute names of the columns. `show(students)` replaces the rows, using `getattr(student, key)` to read each value. Each row's `iid` is the Student ID. `selected_id()` returns the chosen ID or `None`.

### `gui/app.py`
- `enable_high_dpi()`: keeps text sharp on Windows.
- `StudentApp(tk.Tk)`: the window itself.
  - `__init__`: builds everything. Attributes: `database`, `pages` (dictionary of the three screens), `current_page`, `message_bar`, `_message_timer`, `nav_buttons`.
  - `_set_window_size()`: sizes and centres the window to fit your screen.
  - `_build_sidebar()`: makes the three menu buttons in a loop.
  - `show_page(name, student=None)`: refreshes a page, brings it to the front (`tkraise`), highlights the menu.
  - `show_message(text, kind)`: green or red bar for 5 seconds.
  - `_on_mouse_wheel(event)`: scrolls the current page.
  - `report_callback_exception(...)`: safety net that shows unexpected errors in a dialog.

### `gui/dashboard_page.py`
- `RECENT_COLUMNS`: columns of the small table.
- `DashboardPage.__init__`: creates the cards (`self.cards` dictionary), `grade_chart`, `department_chart`, `table`.
- `refresh()`: reads students, calculates, fills everything. `students[:5]` is a **slice**: the first five.

### `gui/students_page.py`
- `COLUMNS`: the table's columns.
- `StudentsPage`: `students` (rows now shown), `search_text`, `count_label`, `table`.
  - `refresh()`: searches and shows results.
  - `_selected_student()`: the chosen student, or an error message.
  - `_on_double_click(event)`, `edit_selected()`, `delete_selected()`, `export_csv()`.

### `gui/student_form.py`
- `FIELDS`: list describing every input. One loop builds the whole form from it.
- `StudentFormPage`: `student_id` (`None` = adding), `original` (student being edited), `variables`, `inputs`, `error_labels` (three dictionaries with the same keys).
  - `_build_field(...)`: one label, input and error line.
  - `load(student)`: empties or fills the form.
  - `reset()`: loads again, undoing your typing.
  - `_clear_errors()`, `_update_preview()` (live grade), `save()`.

### `main.py`, `seed_demo_data.py`, tests
- `main()`: the starting function. `app.mainloop()` waits for your clicks until you close the window.
- `if __name__ == "__main__":` runs `main()` only when you start this file directly.
- `DEMO_STUDENTS`, `seed(database)`: sample data, only if the table is empty.
- In tests: `GOOD_FORM`, `make_student()`, then classes `ValidationTests`, `GradeTests`, `DatabaseTests` (`setUp` makes a temporary database, `tearDown` deletes it) and `ReportTests`. Your real data is never touched.

---

## F. How screen, Python and SQLite connect

```
You click  →  Tkinter calls a method  →  Python checks the data
           →  StudentDatabase runs SQL  →  students.db
           ←  rows come back as Student objects  ←  screen is redrawn
```

**Screen to Python:** you hand Tkinter a function: `FlatButton(buttons, "Save Student", self.save)`. Note there are **no brackets** after `self.save`. We give the function itself, to be run later. `self.save()` would run it immediately.

A `StringVar` is a box shared with a text field: typing changes it, and `.set()` changes the field.

**Python to SQLite:**
```python
with self._connect() as connection:
    connection.execute("SELECT * FROM students WHERE student_id = ?", (student_id,))
```
The `?` is a placeholder. SQLite treats the value purely as data. If you glued text into SQL with an f-string, someone could type SQL commands into your search box (**SQL injection**). `(student_id,)` needs the comma to be a tuple.

---

## G. Add, update, delete, search

**Add**
1. `save()` collects the text into a dictionary.
2. `validate_student_form()` cleans and checks it. Errors? Show them in red and stop.
3. `Student(student_id=None, **values)` creates the object.
4. `add_student()` runs `INSERT`. SQLite creates the ID.
5. A repeated roll number raises `DuplicateRollNumberError`, shown under that field.
6. Otherwise we go to the list and show a green message.

**Update**
1. You select a row and click Edit (or double-click).
2. `get_student(id)` reads the newest version.
3. `show_page("form", student)` → `load(student)` fills the boxes and remembers the ID.
4. `save()` checks again. Because `student_id` is not `None`, it calls `update_student()`.

**Delete**
1. Select a row, click Delete.
2. A Yes/No box appears, with **No** as the default.
3. On Yes, `delete_student(id)` runs `DELETE ... WHERE student_id = ?`. Without `WHERE`, *every* student would be deleted.
4. The list is reloaded.

**Search**
1. `trace_add("write", ...)` calls `refresh()` after each keystroke.
2. `search_students(text)` runs `WHERE full_name LIKE ? OR roll_number LIKE ?`.
3. `%text%` means "contains". So `ar` matches "Aarav" and "Sharma". `LIKE` ignores case for English letters.
4. A typed `%` or `_` is escaped so it is treated as an ordinary character.

---

## H. One record's full journey

You type `ai-101` and marks `450`, then click Save.

| Step | Where | What the data looks like |
|---|---|---|
| 1 | Text boxes | `"ai-101"`, `"450"` (text) |
| 2 | `save()` | `{"roll_number": "ai-101", "marks": "450", ...}` |
| 3 | Validator | `"AI-101"`, `450.0` (number) |
| 4 | `Student` | object; `.grade` is `"A+"` |
| 5 | `_values()` | tuple `(..., "AI-101", ..., 450.0, ...)` |
| 6 | SQLite | a new row in `students.db` |
| 7 | `search_students()` | row → `Student.from_row()` → object |
| 8 | `StudentTable.show()` | `AI-101 ... 450  90.00%  A+` |

The data stays after you close the app because step 6 wrote it to disk.

---

## I. Python concepts you have now seen

Seeing is the first step. You have *learned* one when you can write it yourself.

| Concept | Meaning | Where to find it |
|---|---|---|
| Variables | `total = len(students)` | `stats.py` |
| Data types | `str`, `int`, `float`, `bool`, `None` | `student.py`, `validators.py` |
| Functions | `def calculate_grade(percentage):` | `grades.py` |
| Conditions | `if / elif / else` | `validators.py` |
| Loops | `for minimum, grade in GRADE_SCALE:` | `grades.py`, `student_form.py` |
| Lists | ordered items `["B.Tech", "MCA"]` | `constants.py` |
| Tuples | fixed group `(90, "A+")` | `constants.py`, `_values` |
| Dictionaries | name → value `{"email": "Enter a valid email"}` | `validators.py` |
| Comprehensions | a one-line loop that builds a collection | `get_all_students` |
| f-strings | `f"Deleted {student.full_name}."` | `students_page.py` |
| Classes and objects | blueprint and instance | `student.py` |
| OOP: encapsulation | SQL hidden inside one class | `StudentDatabase` |
| OOP: inheritance | `class StatCard(Card)` | `widgets.py` |
| lambda | a tiny unnamed function | button commands |
| File handling | `with open(path, "w") as file:` | `csv_export.py` |
| Exception handling | `try / except / else / finally` | `database.py`, `student_form.py` |
| Modules and imports | `from utils.grades import calculate_grade` | top of each file |
| Database operations | create, read, update, delete (**CRUD**) | `database.py` |
| Testing | `self.assertEqual(result, expected)` | `tests/test_app.py` |

---

## Try these 5-minute experiments

Open PowerShell in the project folder, type `py`, then:

```python
from utils.grades import calculate_grade
calculate_grade(72)

from utils.validators import validate_student_form
from tests.test_app import GOOD_FORM
validate_student_form({**GOOD_FORM, "marks": "abc"})[1]
```

Type `exit()` to leave. Predict each answer **before** pressing Enter.

## Check yourself

1. Why is `grade` not stored in the database?
2. What would happen if `_connect()` never called `commit()`?
3. Why is there no SQL inside the `gui` folder?

When you can answer these aloud, start `ASSIGNMENTS.md`.

## Reading an error message

Read the **last line first** (what went wrong), then the line above that names your file and line number (where).
