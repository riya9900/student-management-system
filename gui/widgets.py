"""Reusable building blocks: buttons, cards, charts, scrolling area."""

import tkinter as tk
from tkinter import ttk

from gui import theme
from gui.theme import px

BUTTON_COLOURS = {  # kind: (background, hover, text)
    "primary": (theme.PRIMARY, theme.PRIMARY_HOVER, "#ffffff"),
    "danger": (theme.DANGER, theme.DANGER_HOVER, "#ffffff"),
    "secondary": ("#e6eaf5", "#d6dcee", theme.TEXT),
}


class FlatButton(tk.Button):
    """A modern flat button that changes colour under the mouse."""

    def __init__(self, parent, text, command, kind="primary"):
        background, hover, foreground = BUTTON_COLOURS[kind]
        super().__init__(
            parent, text=text, command=command, font=theme.FONT_BOLD,
            bg=background, fg=foreground, activebackground=hover,
            activeforeground=foreground, relief="flat", borderwidth=0,
            padx=px(18), pady=px(7), cursor="hand2",
            highlightthickness=2, highlightbackground=parent["bg"],
            highlightcolor=theme.TEXT,  # outline when reached with Tab
        )
        self.bind("<Enter>", lambda event: self.config(bg=hover))
        self.bind("<Leave>", lambda event: self.config(bg=background))
        self.bind("<Return>", lambda event: self.invoke())


class Card(tk.Frame):
    """A white box with a thin border."""

    def __init__(self, parent, title=None):
        super().__init__(parent, bg=theme.CARD, highlightthickness=1,
                         highlightbackground=theme.BORDER, highlightcolor=theme.BORDER)
        if title:
            tk.Label(self, text=title, font=theme.FONT_HEADING, bg=theme.CARD,
                     fg=theme.TEXT).pack(anchor="w", padx=px(18), pady=(px(14), px(6)))


class StatCard(Card):
    """A dashboard box: coloured strip, title, big number, small note."""

    def __init__(self, parent, title, colour):
        super().__init__(parent)
        tk.Frame(self, bg=colour, height=px(4)).pack(fill="x")
        tk.Label(self, text=title, font=theme.FONT, bg=theme.CARD,
                 fg=theme.MUTED).pack(anchor="w", padx=px(16), pady=(px(12), 0))
        self.value_label = tk.Label(self, font=theme.FONT_NUMBER, bg=theme.CARD,
                                    fg=theme.TEXT)
        self.value_label.pack(anchor="w", padx=px(16))
        self.note_label = tk.Label(self, font=theme.FONT_SMALL, bg=theme.CARD,
                                   fg=theme.MUTED)
        self.note_label.pack(anchor="w", padx=px(16), pady=(0, px(12)))

    def set(self, value, note=""):
        self.value_label.config(text=value)
        self.note_label.config(text=note)


class BarChart(tk.Canvas):
    """A simple horizontal bar chart drawn with rectangles."""

    ROW_HEIGHT = 30

    def __init__(self, parent, label_width, colour):
        super().__init__(parent, bg=theme.CARD, highlightthickness=0, height=px(60))
        self.label_width = px(label_width)
        self.colour = colour
        self.data = {}
        self.bind("<Configure>", lambda event: self.draw())  # redraw on resize

    def set_data(self, data):
        self.data = data
        self.config(height=max(1, len(data)) * px(self.ROW_HEIGHT))
        self.draw()

    def draw(self):
        self.delete("all")
        width = self.winfo_width()
        if not any(self.data.values()):
            self.create_text(0, px(15), text="No data yet", anchor="w",
                             font=theme.FONT, fill=theme.MUTED)
            return

        largest = max(self.data.values())
        bar_space = max(px(20), width - self.label_width - px(40))
        for row, (label, value) in enumerate(self.data.items()):
            middle = row * px(self.ROW_HEIGHT) + px(15)
            self.create_text(0, middle, text=label, anchor="w",
                             font=theme.FONT_SMALL, fill=theme.TEXT)
            end = self.label_width + bar_space * value / largest
            self.create_rectangle(self.label_width, middle - px(6),
                                  end, middle + px(6), fill=self.colour, width=0)
            self.create_text(end + px(8), middle, text=value, anchor="w",
                             font=theme.FONT_SMALL, fill=theme.MUTED)


class ScrollableFrame(tk.Frame):
    """A page that can scroll when the window is small.

    Put widgets inside  self.body .
    """

    def __init__(self, parent):
        super().__init__(parent, bg=theme.BACKGROUND)
        self.canvas = tk.Canvas(self, bg=theme.BACKGROUND, highlightthickness=0)
        scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)

        self.body = tk.Frame(self.canvas, bg=theme.BACKGROUND)
        window = self.canvas.create_window((0, 0), window=self.body, anchor="nw")
        # Keep the scroll area and the width in step with the contents.
        self.body.bind("<Configure>", lambda e: self.canvas.configure(
            scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>", lambda e: self.canvas.itemconfigure(
            window, width=e.width))

    def scroll(self, steps):
        if self.body.winfo_height() > self.canvas.winfo_height():
            self.canvas.yview_scroll(steps, "units")

    def scroll_to_top(self):
        self.canvas.yview_moveto(0)


class StudentTable(tk.Frame):
    """A table of students with scrollbars and striped rows."""

    def __init__(self, parent, columns, height=10, horizontal_scroll=True):
        """columns is a list of (attribute name, heading, width)."""
        super().__init__(parent, bg=theme.CARD)
        self.keys = [key for key, _, _ in columns]
        self.tree = ttk.Treeview(self, columns=self.keys, show="headings",
                                 height=height, selectmode="browse")
        for key, heading, width in columns:
            anchor = "w" if key in ("full_name", "email", "department") else "center"
            self.tree.heading(key, text=heading, anchor=anchor)
            self.tree.column(key, width=px(width), minwidth=px(50), anchor=anchor,
                             stretch=key in ("full_name", "department"))
        self.tree.tag_configure("odd", background=theme.STRIPE)

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        self.tree.grid(row=0, column=0, sticky="nsew")

        vertical = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview)
        vertical.grid(row=0, column=1, sticky="ns")
        self.tree.configure(yscrollcommand=vertical.set)
        if horizontal_scroll:
            horizontal = ttk.Scrollbar(self, orient="horizontal", command=self.tree.xview)
            horizontal.grid(row=1, column=0, sticky="ew")
            self.tree.configure(xscrollcommand=horizontal.set)

    def show(self, students):
        """Replace all rows with these students."""
        self.tree.delete(*self.tree.get_children())
        for number, student in enumerate(students):
            values = []
            for key in self.keys:
                value = getattr(student, key)  # e.g. student.full_name
                if key == "marks":
                    value = f"{value:g}"       # 450.0 is shown as 450
                elif key == "percentage":
                    value = f"{value:.2f}%"
                values.append(value)
            self.tree.insert("", "end", iid=str(student.student_id), values=values,
                             tags=("odd",) if number % 2 else ())

    def selected_id(self):
        """The Student ID of the highlighted row, or None."""
        selection = self.tree.selection()
        return int(selection[0]) if selection else None
