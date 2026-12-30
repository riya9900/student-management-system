"""The main window: sidebar, message bar and the page area."""

import ctypes
import sys
import tkinter as tk
import traceback
from tkinter import messagebox

from gui import theme
from gui.dashboard_page import DashboardPage
from gui.student_form import StudentFormPage
from gui.students_page import StudentsPage
from gui.theme import px
from utils.constants import APP_NAME, APP_SUBTITLE


def enable_high_dpi():
    """Ask Windows not to stretch (blur) the window."""
    if sys.platform == "win32":
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except (AttributeError, OSError):
            pass  # very old Windows: the app still works, just less sharp


class StudentApp(tk.Tk):
    """The application window. It IS a Tk window (inheritance)."""

    def __init__(self, database):
        super().__init__()
        self.database = database
        self.title(f"{APP_NAME} | {APP_SUBTITLE}")
        theme.set_scale(self)
        theme.apply_styles(self)
        self.configure(bg=theme.BACKGROUND)
        self._set_window_size()
        self._message_timer = None

        self._build_sidebar()

        content = tk.Frame(self, bg=theme.BACKGROUND)
        content.pack(side="left", fill="both", expand=True)
        content.grid_rowconfigure(1, weight=1)
        content.grid_columnconfigure(0, weight=1)

        self.message_bar = tk.Label(content, font=theme.FONT_BOLD, anchor="w",
                                    padx=px(20), pady=px(9))
        self.message_bar.grid(row=0, column=0, sticky="ew")
        self.message_bar.grid_remove()  # hidden until there is a message

        # All pages sit in the same place; we raise the one we want to see.
        self.pages = {
            "dashboard": DashboardPage(content, self),
            "students": StudentsPage(content, self),
            "form": StudentFormPage(content, self),
        }
        for page in self.pages.values():
            page.grid(row=1, column=0, sticky="nsew")
        self.current_page = None

        for event in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            self.bind_all(event, self._on_mouse_wheel)

        self.show_page("dashboard")

    def _set_window_size(self):
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        width = min(px(1220), int(screen_width * 0.96))
        height = min(px(760), int(screen_height * 0.88))
        x = (screen_width - width) // 2
        y = max(0, (screen_height - height) // 3)
        self.geometry(f"{width}x{height}+{x}+{y}")
        self.minsize(min(px(980), width), min(px(560), height))

    def _build_sidebar(self):
        sidebar = tk.Frame(self, bg=theme.SIDEBAR, width=px(220))
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)  # keep the fixed width

        tk.Label(sidebar, text=APP_NAME, font=(theme.FAMILY, 18, "bold"),
                 bg=theme.SIDEBAR, fg="#ffffff").pack(anchor="w", padx=px(22), pady=(px(24), 0))
        tk.Label(sidebar, text=APP_SUBTITLE, font=theme.FONT_SMALL, bg=theme.SIDEBAR,
                 fg=theme.SIDEBAR_TEXT).pack(anchor="w", padx=px(22), pady=(0, px(28)))

        self.nav_buttons = {}
        for name, label in [("dashboard", "Dashboard"), ("students", "Students"),
                            ("form", "Add Student")]:
            button = tk.Button(
                sidebar, text=label, font=theme.FONT_BOLD, anchor="w",
                bg=theme.SIDEBAR, fg=theme.SIDEBAR_TEXT, relief="flat",
                borderwidth=0, padx=px(22), pady=px(11), cursor="hand2",
                activebackground=theme.SIDEBAR_HOVER, activeforeground="#ffffff",
                highlightthickness=0,
                # name=name remembers THIS loop value for later.
                command=lambda name=name: self.show_page(name),
            )
            button.pack(fill="x", pady=px(2))
            self.nav_buttons[name] = button

    def show_page(self, name, student=None):
        """Switch screens. Pass a student to open the form in edit mode."""
        page = self.pages[name]
        if name == "form":
            page.load(student)
        else:
            page.refresh()
        page.tkraise()
        self.current_page = page

        # While editing, "Students" stays highlighted (not "Add Student").
        highlighted = "students" if name == "form" and student else name
        for button_name, button in self.nav_buttons.items():
            active = button_name == highlighted
            button.config(bg=theme.PRIMARY if active else theme.SIDEBAR,
                          fg="#ffffff" if active else theme.SIDEBAR_TEXT)

    def show_message(self, text, kind="success"):
        """Show a green or red message bar that disappears after a while."""
        success = kind == "success"
        self.message_bar.config(
            text=("✔  " if success else "✖  ") + text,
            bg=theme.SUCCESS_BG if success else theme.DANGER_BG,
            fg=theme.SUCCESS if success else theme.DANGER,
        )
        self.message_bar.grid()
        if self._message_timer:
            self.after_cancel(self._message_timer)
        self._message_timer = self.after(5000, self.message_bar.grid_remove)

    def _on_mouse_wheel(self, event):
        # Ignore wheel events from pop-ups (their widget is given as text).
        if isinstance(event.widget, str):
            return
        # A table that has hidden rows scrolls itself, so leave the page still.
        if event.widget.winfo_class() == "Treeview" and event.widget.yview() != (0.0, 1.0):
            return
        scroller = getattr(self.current_page, "scroller", None)
        if scroller:
            down = event.num == 5 or event.delta < 0
            scroller.scroll(3 if down else -3)

    def report_callback_exception(self, exc_type, error, trace):
        """Tkinter calls this if a button's code crashes unexpectedly."""
        traceback.print_exception(exc_type, error, trace)
        messagebox.showerror("Something went wrong", str(error), parent=self)
