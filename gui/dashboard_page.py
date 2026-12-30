"""The first screen: statistics, charts and recent students."""

import tkinter as tk

from database import DatabaseError
from gui import theme
from gui.theme import px
from gui.widgets import BarChart, Card, FlatButton, ScrollableFrame, StatCard, StudentTable
from utils.constants import MAX_MARKS, PASS_PERCENTAGE
from utils.stats import calculate_statistics

RECENT_COLUMNS = [
    ("roll_number", "Roll No", 90),
    ("full_name", "Name", 180),
    ("department", "Department", 220),
    ("grade", "Grade", 70),
    ("registration_date", "Registered", 110),
]


class DashboardPage(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=theme.BACKGROUND)
        self.app = app
        self.scroller = ScrollableFrame(self)
        self.scroller.pack(fill="both", expand=True)
        page = self.scroller.body

        header = tk.Frame(page, bg=theme.BACKGROUND)
        header.pack(fill="x", padx=px(24), pady=(px(20), px(14)))
        tk.Label(header, text="Dashboard", font=theme.FONT_TITLE,
                 bg=theme.BACKGROUND, fg=theme.TEXT).pack(side="left")
        FlatButton(header, "+ Add Student",
                   lambda: app.show_page("form")).pack(side="right")

        # Four statistic cards in one row, all the same width.
        cards = tk.Frame(page, bg=theme.BACKGROUND)
        cards.pack(fill="x", padx=px(18))
        self.cards = {}
        for column, (key, title, colour) in enumerate([
            ("total", "Total Students", theme.PRIMARY),
            ("average", "Average Marks", theme.PURPLE),
            ("pass_rate", "Pass Rate", theme.SUCCESS),
            ("top", "Highest Score", theme.WARNING),
        ]):
            cards.grid_columnconfigure(column, weight=1, uniform="cards")
            self.cards[key] = StatCard(cards, title, colour)
            self.cards[key].grid(row=0, column=column, sticky="nsew", padx=px(6))

        charts = tk.Frame(page, bg=theme.BACKGROUND)
        charts.pack(fill="x", padx=px(18), pady=px(12))
        charts.grid_columnconfigure(0, weight=1, uniform="charts")
        charts.grid_columnconfigure(1, weight=1, uniform="charts")

        grade_card = Card(charts, "Grade Distribution")
        grade_card.grid(row=0, column=0, sticky="nsew", padx=px(6))
        self.grade_chart = BarChart(grade_card, label_width=40, colour=theme.PRIMARY)
        self.grade_chart.pack(fill="x", padx=px(18), pady=(0, px(14)))

        department_card = Card(charts, "Students by Department")
        department_card.grid(row=0, column=1, sticky="nsew", padx=px(6))
        self.department_chart = BarChart(department_card, label_width=170,
                                         colour=theme.PURPLE)
        self.department_chart.pack(fill="x", padx=px(18), pady=(0, px(14)))

        recent = Card(page, "Recently Added")
        recent.pack(fill="x", padx=px(24), pady=(0, px(24)))
        self.table = StudentTable(recent, RECENT_COLUMNS, height=5,
                                  horizontal_scroll=False)
        self.table.pack(fill="x", padx=px(18), pady=(0, px(16)))

    def refresh(self):
        """Read fresh data and update everything on this page."""
        try:
            students = self.app.database.get_all_students()
        except DatabaseError as error:
            self.app.show_message(str(error), "error")
            return

        stats = calculate_statistics(students)
        self.cards["total"].set(stats["total"], "registered students")
        self.cards["average"].set(
            f"{stats['average_marks']:.1f}",
            f"out of {MAX_MARKS}  ({stats['average_percentage']:.1f}%)")
        self.cards["pass_rate"].set(
            f"{stats['pass_rate']:.0f}%", f"scored {PASS_PERCENTAGE}% or more")

        top = stats["top_student"]
        if top:
            self.cards["top"].set(f"{top.percentage:.1f}%", top.full_name[:28])
        else:
            self.cards["top"].set("-", "no students yet")

        self.grade_chart.set_data(stats["grade_counts"])
        self.department_chart.set_data(stats["department_counts"])
        self.table.show(students[:5])  # newest five
        self.scroller.scroll_to_top()
