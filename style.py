import os
import tkinter as tk
from tkinter import ttk

try:
    from PIL import Image, ImageTk
except ImportError:
    Image = ImageTk = None

IMAGES_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "images")

COLOR_BG = "#FFFFFF"
COLOR_PANEL = "#DAA520"
COLOR_BTN = "#B8860B"
COLOR_DISCOUNT = "#F4A460"
COLOR_EMPTY = "#ADD8E6"
COLOR_TEXT = "#1a1a1a"

FONT = ("Calibri", 11)
FONT_BOLD = ("Calibri", 11, "bold")
FONT_TITLE = ("Calibri", 16, "bold")
FONT_STRIKE = ("Calibri", 10, "overstrike")


def apply_style(root):
    root.configure(bg=COLOR_BG)
    try:
        root.option_add("*Font", FONT)
        root.option_add("*Background", COLOR_BG)
        root.option_add("*Entry.Background", COLOR_BG)
        root.option_add("*Text.Background", COLOR_BG)
    except tk.TclError:
        pass
    setup_ttk_styles(root)


def setup_ttk_styles(root):
    style = ttk.Style(root)
    try:
        style.theme_use("clam")
    except tk.TclError:
        pass
    style.configure("TCombobox", font=FONT)
    style.configure("TScrollbar", background=COLOR_PANEL)
    style.configure("Treeview", font=FONT, background=COLOR_BG, fieldbackground=COLOR_BG, rowheight=24)
    style.configure("Treeview.Heading", font=FONT_BOLD, background=COLOR_PANEL, foreground=COLOR_TEXT)
    style.map("Treeview", background=[("selected", COLOR_BTN)])


def setup_icon(root):
    for name in ("Icon.ico", "icon.ico"):
        path = os.path.join(IMAGES_DIR, name)
        if os.path.exists(path):
            try:
                root.iconbitmap(path)
                return
            except tk.TclError:
                pass


def load_logo(height=44):
    if not Image or not ImageTk:
        return None
    for name in ("icon.png", "icon.jpg"):
        path = os.path.join(IMAGES_DIR, name)
        if os.path.exists(path):
            try:
                img = Image.open(path)
                ratio = height / img.height
                width = int(img.width * ratio)
                img = img.resize((width, height), Image.Resampling.LANCZOS)
                return ImageTk.PhotoImage(img)
            except OSError:
                pass
    return None


def btn(parent, text, cmd, primary=False):
    return tk.Button(
        parent,
        text=text,
        command=cmd,
        font=FONT_BOLD if primary else FONT,
        bg=COLOR_BTN if primary else COLOR_PANEL,
        fg=COLOR_TEXT,
        activebackground=COLOR_BTN,
        activeforeground=COLOR_TEXT,
        relief=tk.FLAT,
        padx=14,
        pady=7,
        cursor="hand2",
        bd=0,
    )
