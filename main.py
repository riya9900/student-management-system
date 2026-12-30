"""Start the Student Management System.

Run this file:  python main.py
"""

import sys
from tkinter import messagebox

from database import DatabaseError, StudentDatabase
from gui.app import StudentApp, enable_high_dpi
from utils.constants import DATABASE_PATH


def main():
    # Must be called before the first window is created (sharp text on Windows).
    enable_high_dpi()

    try:
        database = StudentDatabase(DATABASE_PATH)
    except DatabaseError as error:
        messagebox.showerror("Cannot open database", str(error))
        sys.exit(1)

    app = StudentApp(database)
    app.mainloop()  # Keeps the window open and waits for clicks and typing.


# True only when this file is run directly, not when it is imported.
if __name__ == "__main__":
    main()
