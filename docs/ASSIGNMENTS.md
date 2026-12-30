# 10 Assignments

**How to use these**

1. Do them in order. Before each one, copy the project folder as a backup (or make a Git commit).
2. Try for at least 30 minutes before asking for help.
3. When stuck, tell your mentor: *what you tried, what you expected, what happened, and the full error*.
4. After every change run `py -m unittest -v` and then `py main.py`.

No solutions are given on purpose.

---

### 1. Make it your college (very easy)
Change the app name and the sidebar colour.
**Practises:** variables, strings, constants.
**Look in:** `utils/constants.py`, `gui/theme.py`.
**Done when:** your name and colour appear after restarting.

### 2. Add a department and a course (very easy)
**Practises:** lists.
**Look in:** `utils/constants.py`.
**Done when:** you can save a student with the new values.
**Think:** what happens to an old student if you *rename* a department? Try it on demo data and edit that student.

### 3. Change the grading (easy)
Add grade `O` for 95% and above.
**Practises:** tuples, loops, conditions, reading tests.
**Look in:** `utils/constants.py`, `utils/grades.py`, `tests/test_app.py`.
**Done when:** 480 marks shows `O` and all tests pass. A test will fail at first: decide whether the code or the test is wrong.

### 4. A fifth dashboard card: Lowest Score (easy)
**Practises:** `min()`, dictionaries, using an existing class again.
**Look in:** `utils/stats.py`, `gui/dashboard_page.py`.
**Done when:** it is correct with data and does not crash with no students.

### 5. Search by email too (easy to medium)
**Practises:** SQL `WHERE` and `OR`, parameters.
**Look in:** `database.py`, `gui/students_page.py`.
**Done when:** typing part of an email finds the student, and you wrote a test for it.

### 6. Sort by clicking a column heading (medium)
Click once for ascending, again for descending.
**Practises:** `sorted()`, `key=`, `lambda`, callbacks.
**Look in:** `StudentTable` in `gui/widgets.py`.
**Done when:** marks sort as numbers (90 before 450), not as text.

### 7. Department filter (medium)
Add a dropdown with "All departments" on the Students page, working together with search.
**Practises:** Comboboxes, events, combining two conditions.
**Look in:** `gui/students_page.py`, `database.py`.
**Done when:** search and filter work together, and Export CSV writes only the filtered rows.

### 8. Department report (medium to hard)
Show each department's student count, average percentage and pass rate.
**Practises:** grouping data in dictionaries, building a new page.
**Look in:** `utils/stats.py`, `gui/app.py`.
**Done when:** a new sidebar item opens your page, and you tested the calculation.

### 9. Add a new field: Date of Birth (hard)
**Practises:** following data through every layer.
**Look for:** every place that mentions `phone`.
**Done when:** you can add, edit, view and export it, **and your old students are still there**.
**Think:** `CREATE TABLE IF NOT EXISTS` will not change a table that already exists. Read about `ALTER TABLE`. Back up `data/students.db` first.

### 10. Import students from CSV (hard)
**Practises:** file reading, validation, exception handling.
**Look in:** `utils/csv_export.py`, `utils/validators.py`.
**Done when:** good rows are saved, and bad or duplicate rows are listed with their row number and reason. Test with an empty file and a file with missing columns.
