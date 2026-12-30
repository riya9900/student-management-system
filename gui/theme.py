"""Colours, fonts and table/dropdown styles for the whole application."""

from tkinter import ttk

# Colours
SIDEBAR = "#101a33"
SIDEBAR_HOVER = "#1d2b4f"
SIDEBAR_TEXT = "#c7d2e8"
BACKGROUND = "#f3f5fa"
CARD = "#ffffff"
BORDER = "#e2e7f0"
TEXT = "#17213a"
MUTED = "#66728a"
PRIMARY = "#3b5bdb"
PRIMARY_HOVER = "#2f4ac0"
SUCCESS = "#1f8a55"
SUCCESS_BG = "#e3f6ec"
DANGER = "#d03b3b"
DANGER_HOVER = "#b02e2e"
DANGER_BG = "#fdeaea"
WARNING = "#c77700"
PURPLE = "#7048c8"
STRIPE = "#f8f9fd"
SELECTED = "#dbe4ff"

# Fonts (Segoe UI comes with Windows)
FAMILY = "Segoe UI"
FONT = (FAMILY, 10)
FONT_BOLD = (FAMILY, 10, "bold")
FONT_SMALL = (FAMILY, 9)
FONT_HEADING = (FAMILY, 13, "bold")
FONT_TITLE = (FAMILY, 20, "bold")
FONT_NUMBER = (FAMILY, 24, "bold")

_scale = 1.0


def set_scale(root):
    """Remember the screen's zoom level (100%, 125%, 150%...)."""
    global _scale
    _scale = max(1.0, root.winfo_fpixels("1i") / 96)


def px(pixels):
    """Convert a size designed for 100% zoom to this screen's zoom."""
    return round(pixels * _scale)


def apply_styles(root):
    style = ttk.Style(root)
    style.theme_use("clam")  # "clam" lets us change colours

    style.configure("Treeview", font=FONT, rowheight=px(34), background=CARD,
                    fieldbackground=CARD, foreground=TEXT, borderwidth=0)
    style.configure("Treeview.Heading", font=FONT_BOLD, background="#eaeefa",
                    foreground=TEXT, relief="flat", padding=(px(8), px(8)))
    style.map("Treeview.Heading", background=[("active", "#dde3f6")])
    style.map("Treeview", background=[("selected", SELECTED)],
              foreground=[("selected", TEXT)])

    style.configure("TCombobox", padding=px(6), fieldbackground=CARD,
                    background=CARD, bordercolor=BORDER, lightcolor=BORDER,
                    darkcolor=BORDER, arrowsize=px(14))
    style.map("TCombobox", fieldbackground=[("readonly", CARD)],
              selectbackground=[("readonly", CARD)],
              selectforeground=[("readonly", TEXT)],
              bordercolor=[("focus", PRIMARY)])
    root.option_add("*TCombobox*Listbox.font", FONT)

    for orientation in ("Vertical", "Horizontal"):
        style.configure(f"{orientation}.TScrollbar", background="#cbd3e3",
                        troughcolor=BACKGROUND, bordercolor=BACKGROUND,
                        lightcolor="#cbd3e3", darkcolor="#cbd3e3",
                        arrowcolor=MUTED, arrowsize=px(13))

    # Stop the mouse wheel from silently changing a dropdown's value.
    for event in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
        root.unbind_class("TCombobox", event)
