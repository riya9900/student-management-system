# EduManage: Student Management System

**[⬇ Download for Windows](https://github.com/riya9900/student-management-system/releases/latest/download/EduManage.exe)**

Windows may warn about an unknown app, because the file is not digitally signed.


A desktop application for a small college to manage student records, built with Python, Tkinter and SQLite.

## Features

- Dashboard: total students, average marks, pass rate, highest score, grade and department charts, recently added students
- Add, view, edit and delete student records (delete asks for confirmation)
- Live search by name or roll number
- Automatic percentage and grade, previewed while you type
- Input validation with a message under each wrong field
- Duplicate roll numbers are blocked (ignoring upper/lower case)
- Export to CSV (the whole list, or just the current search results)
- Permanent storage in SQLite using parameterised queries

## Technology Stack

| Part | Tool |
|---|---|
| Language | Python 3.10 or newer |
| Interface | Tkinter and ttk |
| Database | SQLite (`sqlite3`) |
| Export | `csv` |
| Tests | `unittest` |

Only the Python standard library is used.

## Folder Structure

```
├── main.py               Starts the application
├── student.py            Student class (one record)
├── database.py           All SQL code
├── seed_demo_data.py     Optional sample students
├── gui/
│   ├── app.py            Main window, sidebar, messages
│   ├── dashboard_page.py Statistics and charts
│   ├── students_page.py  Table, search, delete, export
│   ├── student_form.py   Add and edit form
│   ├── widgets.py        Reusable buttons, cards, charts, table
│   └── theme.py          Colours, fonts, styles
├── utils/
│   ├── constants.py      Departments, courses, grade scale
│   ├── validators.py     Input checking
│   ├── grades.py         Percentage and grade
│   ├── stats.py          Dashboard calculations
│   └── csv_export.py     CSV writing
├── tests/test_app.py     Automated tests
├── data/                 The database is created here
├── docs/                 Learning guide and assignments
└── assets/screenshots/   Screenshots for this README
```

## Installation

1. Install [Python](https://www.python.org/downloads/) (keep "tcl/tk and IDLE" selected).
2. Clone or download this project.
3. There are no third-party packages to install.

## How to Run

In PowerShell, inside the project folder:

```powershell
py main.py
```

Optional sample data (only added when the database is empty):

```powershell
py seed_demo_data.py
```

Run the tests:

```powershell
py -m unittest -v
```

## Grading

Marks are entered out of 500.

| Percentage | 90+ | 80+ | 70+ | 60+ | 50+ | 40+ | Below 40 |
|---|---|---|---|---|---|---|---|
| Grade | A+ | A | B | C | D | E | F |

## Screenshots

![Dashboard](assets/screenshots/dashboard.png)

![Student list](assets/screenshots/students.png)

![Add student form](assets/screenshots/add-student.png)

## Current Limitations

- Single user on one computer, with no login
- One total mark per student (no subject-wise marks)
- No CSV import and no automatic backups

## Future Improvements

- Department filter and column sorting
- Subject-wise marks and printable report cards
- CSV import and database backup
- Login with admin and staff roles
