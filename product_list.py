import os
import tkinter as tk
from tkinter import messagebox, ttk

from PIL import Image, ImageTk

from db_manager import PRODUCT_SELECT, get_connection
from utils import matches_search
from paths import PLACEHOLDER_IMAGE, resolve_photo_path
from roles import ADMIN_ROLES, FILTER_ROLES, ROLE_GUEST
from style import (
    COLOR_BG,
    COLOR_BTN,
    COLOR_DISCOUNT,
    COLOR_EMPTY,
    COLOR_PANEL,
    COLOR_TEXT,
    FONT,
    FONT_BOLD,
    FONT_STRIKE,
    FONT_TITLE,
    apply_style,
    btn,
    load_logo,
    setup_icon,
)

SORTS = [
    ("price_asc", "Цена ↑"),
    ("price_desc", "Цена ↓"),
    ("stock_asc", "Количество на складе ↑"),
    ("stock_desc", "Количество на складе ↓"),
    ("discount_asc", "Скидка ↑"),
    ("discount_desc", "Скидка ↓"),
]
SORT_SQL = {
    "price_asc": "p.price ASC",
    "price_desc": "p.price DESC",
    "stock_asc": "p.stock ASC",
    "stock_desc": "p.stock DESC",
    "discount_asc": "p.discount ASC",
    "discount_desc": "p.discount DESC",
}


class ProductListWindow:
    _editor = None

    def __init__(self, root, role, full_name):
        self.root = root
        self.role = role
        self.full_name = full_name
        self.sel = None
        self._imgs = []
        self._sort = "price_asc"
        self.can_filter = role in FILTER_ROLES
        self.is_admin = role in ADMIN_ROLES

        self.root.title("Список товаров | ООО «СтройМатериалы»")
        self.root.geometry("1260x720")
        apply_style(root)
        setup_icon(root)

        top = tk.Frame(root, bg=COLOR_BTN, height=56)
        top.pack(fill=tk.X)
        top.pack_propagate(False)
        inner = tk.Frame(top, bg=COLOR_BTN)
        inner.pack(fill=tk.BOTH, expand=True, padx=16, pady=10)

        left = tk.Frame(inner, bg=COLOR_BTN)
        left.pack(side=tk.LEFT)
        logo = load_logo(32)
        if logo:
            self._logo = logo
            tk.Label(left, image=logo, bg=COLOR_BTN).pack(side=tk.LEFT, padx=(0, 10))
        titles = tk.Frame(left, bg=COLOR_BTN)
        titles.pack(side=tk.LEFT)
        tk.Label(titles, text="ООО «СтройМатериалы»", font=FONT_BOLD, bg=COLOR_BTN, fg=COLOR_BG).pack(anchor=tk.W)
        tk.Label(titles, text="Каталог товаров", font=FONT, bg=COLOR_BTN, fg="#f5f0e6").pack(anchor=tk.W)

        right = tk.Frame(inner, bg=COLOR_BTN)
        right.pack(side=tk.RIGHT)
        if full_name:
            tk.Label(right, text=full_name, font=FONT_BOLD, bg=COLOR_BTN, fg=COLOR_BG).pack(side=tk.RIGHT, padx=(12, 0))
        if role != ROLE_GUEST:
            tk.Label(right, text=role, font=FONT, bg=COLOR_BTN, fg="#f5f0e6").pack(side=tk.RIGHT, padx=(12, 0))
        btn(right, "Выход", self._logout).pack(side=tk.RIGHT)

        body = tk.Frame(root, bg=COLOR_BG)
        body.pack(fill=tk.BOTH, expand=True)

        if self.can_filter:
            self._sidebar(body)
        else:
            self.side = None

        main = tk.Frame(body, bg=COLOR_BG)
        padx_left = 0 if self.side else 8
        main.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(padx_left, 8), pady=8)

        self.cv = tk.Canvas(main, bg=COLOR_BG, highlightthickness=0)
        sb = ttk.Scrollbar(main, orient=tk.VERTICAL, command=self.cv.yview)
        self.box = tk.Frame(self.cv, bg=COLOR_BG)
        self.box.bind("<Configure>", lambda e: self.cv.configure(scrollregion=self.cv.bbox("all")))
        self._win = self.cv.create_window((0, 0), window=self.box, anchor="nw")
        self.cv.bind("<Configure>", lambda e: self.cv.itemconfig(self._win, width=e.width))
        self.cv.configure(yscrollcommand=sb.set)
        self.cv.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        sb.pack(side=tk.RIGHT, fill=tk.Y)
        self.cv.bind_all("<MouseWheel>", self._on_mousewheel)

        foot = tk.Frame(root, bg=COLOR_PANEL, height=48)
        foot.pack(fill=tk.X)
        foot.pack_propagate(False)
        fb = tk.Frame(foot, bg=COLOR_PANEL)
        fb.pack(fill=tk.BOTH, expand=True, padx=12, pady=6)

        if self.is_admin:
            btn(fb, "Добавить товар", self._add).pack(side=tk.LEFT, padx=4)
            btn(fb, "Удалить товар", self._del).pack(side=tk.LEFT, padx=4)
        if self.can_filter:
            btn(fb, "Заказы", self._orders, primary=True).pack(side=tk.RIGHT, padx=4)

        self.refresh()

    def _on_mousewheel(self, event):
        self.cv.yview_scroll(int(-event.delta / 120), "units")

    def _sidebar(self, parent):
        self.side = tk.Frame(parent, bg=COLOR_PANEL, width=220)
        self.side.pack(side=tk.LEFT, fill=tk.Y, padx=(8, 0), pady=8)
        self.side.pack_propagate(False)

        tk.Label(self.side, text="Поиск и фильтры", font=FONT_BOLD, bg=COLOR_PANEL).pack(anchor=tk.W, padx=10, pady=(10, 6))
        tk.Label(self.side, text="Поиск", font=FONT, bg=COLOR_PANEL).pack(anchor=tk.W, padx=10)
        self.q = tk.StringVar()
        self.q.trace_add("write", lambda *_: self.refresh())
        tk.Entry(self.side, textvariable=self.q, font=FONT).pack(fill=tk.X, padx=10, pady=4)

        tk.Label(self.side, text="Производитель", font=FONT, bg=COLOR_PANEL).pack(anchor=tk.W, padx=10, pady=(8, 0))
        self.mfr = tk.StringVar(value="Все производители")
        self.mfr_box = ttk.Combobox(self.side, textvariable=self.mfr, state="readonly")
        self.mfr_box.pack(fill=tk.X, padx=10, pady=4)
        self.mfr.trace_add("write", lambda *_: self.refresh())

        tk.Label(self.side, text="Сортировка", font=FONT, bg=COLOR_PANEL).pack(anchor=tk.W, padx=10, pady=(8, 0))
        self.sort_box = ttk.Combobox(self.side, values=[label for _, label in SORTS], state="readonly")
        self.sort_box.current(0)
        self.sort_box.pack(fill=tk.X, padx=10, pady=4)
        self.sort_box.bind("<<ComboboxSelected>>", self._pick_sort)

        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT name FROM manufacturers WHERE name IS NOT NULL AND name != '' ORDER BY name"
        )
        self.mfr_box["values"] = ["Все производители"] + [row[0] for row in cursor.fetchall()]
        conn.close()

    def _pick_sort(self, _event=None):
        label = self.sort_box.get()
        for key, item_label in SORTS:
            if item_label == label:
                self._sort = key
                break
        self.refresh()

    def refresh(self):
        for widget in self.box.winfo_children():
            widget.destroy()
        self._imgs.clear()

        sql = PRODUCT_SELECT + " WHERE 1=1"
        params = []
        search_query = ""
        if self.can_filter and self.side:
            search_query = self.q.get().strip()
            manufacturer = self.mfr.get()
            if manufacturer and manufacturer != "Все производители":
                sql += " AND m.name=?"
                params.append(manufacturer)
            sql += " ORDER BY " + SORT_SQL[self._sort]
        else:
            sql += " ORDER BY p.name ASC"

        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(sql, params)
        rows = cursor.fetchall()
        conn.close()

        if search_query:
            rows = [row for row in rows if matches_search(search_query, row)]

        if not rows:
            tk.Label(self.box, text="Товары не найдены.", font=FONT, bg=COLOR_BG).pack(pady=30)
            return

        for row in rows:
            self._card(row)
        self.box.update_idletasks()
        self.cv.configure(scrollregion=self.cv.bbox("all"))

    def _show_photo(self, parent, path, bg, use_placeholder=False):
        try:
            image = Image.open(path)
            image.thumbnail((84, 84), Image.Resampling.LANCZOS)
            tk_image = ImageTk.PhotoImage(image)
            self._imgs.append(tk_image)
            tk.Label(parent, image=tk_image, bg=bg).pack(expand=True)
        except (OSError, ValueError, AttributeError):
            if not use_placeholder:
                self._show_photo(parent, PLACEHOLDER_IMAGE, bg, use_placeholder=True)
            else:
                tk.Label(parent, text="Нет фото", bg=bg, font=FONT).pack(expand=True)

    def _card(self, row):
        art, name, cat, desc, mfr, sup, price, unit, stock, disc, photo = row
        disc = disc or 0
        stock = stock or 0
        bg = COLOR_BG
        if disc > 12:
            bg = COLOR_DISCOUNT
        elif stock == 0:
            bg = COLOR_EMPTY

        frame = tk.Frame(self.box, bg=bg, highlightbackground=COLOR_BTN, highlightthickness=1)
        frame.pack(fill=tk.X, pady=3, padx=2)

        def on_click(event, article=art):
            self.sel = article
            if self.is_admin:
                self._edit(article)

        frame.bind("<Button-1>", on_click)

        pic = tk.Frame(frame, bg=bg, width=90, height=90)
        pic.pack(side=tk.LEFT, padx=8, pady=8)
        pic.pack_propagate(False)
        path = resolve_photo_path(photo, article=art)
        self._show_photo(pic, path, bg)

        info = tk.Frame(frame, bg=bg)
        info.pack(side=tk.LEFT, fill=tk.X, expand=True, pady=6)

        tk.Label(info, text=name, font=FONT_BOLD, bg=bg, anchor=tk.W).pack(fill=tk.X)
        tk.Label(info, text=f"Категория: {cat}", font=FONT, bg=bg, fg="#555", anchor=tk.W).pack(fill=tk.X)
        tk.Label(info, text=f"Описание: {desc}", font=FONT, bg=bg, anchor=tk.W, wraplength=750, justify=tk.LEFT).pack(fill=tk.X)
        tk.Label(info, text=f"Производитель: {mfr}", font=FONT, bg=bg, anchor=tk.W).pack(fill=tk.X)
        tk.Label(info, text=f"Поставщик: {sup}", font=FONT, bg=bg, anchor=tk.W).pack(fill=tk.X)

        price_row = tk.Frame(info, bg=bg)
        price_row.pack(anchor=tk.W, pady=2)
        final_price = price * (100 - disc) / 100
        if disc > 0:
            tk.Label(price_row, text=f"{price:.2f} ₽", font=FONT_STRIKE, fg="#FF0000", bg=bg).pack(side=tk.LEFT)
            tk.Label(price_row, text=f"  {final_price:.2f} ₽", font=FONT_BOLD, fg="#000000", bg=bg).pack(side=tk.LEFT)
        else:
            tk.Label(price_row, text=f"{price:.2f} ₽", font=FONT_BOLD, bg=bg).pack(side=tk.LEFT)

        tk.Label(info, text=f"Единица измерения: {unit}", font=FONT, bg=bg, anchor=tk.W).pack(fill=tk.X)
        tk.Label(info, text=f"Количество на складе: {stock}", font=FONT, bg=bg, anchor=tk.W).pack(fill=tk.X)
        tk.Label(info, text=f"Действующая скидка: {disc}%", font=FONT, bg=bg, anchor=tk.W).pack(fill=tk.X)

    def _logout(self):
        self.cv.unbind_all("<MouseWheel>")
        self.root.destroy()
        from auth import LoginWindow

        root = tk.Tk()
        apply_style(root)
        setup_icon(root)
        LoginWindow(root)
        root.mainloop()

    def _block_edit(self):
        if ProductListWindow._editor and ProductListWindow._editor.winfo_exists():
            messagebox.showwarning(
                "Редактирование недоступно",
                "Уже открыто окно редактирования товара.\n"
                "Закройте его, чтобы открыть другой товар.",
            )
            return True
        return False

    def _add(self):
        if self._block_edit():
            return
        from product_edit import ProductEditForm

        ProductListWindow._editor = ProductEditForm(self.root, self._saved)

    def _edit(self, article):
        if self._block_edit():
            return
        from product_edit import ProductEditForm

        ProductListWindow._editor = ProductEditForm(self.root, self._saved, article)

    def _saved(self):
        ProductListWindow._editor = None
        self.refresh()

    def _del(self):
        if not self.sel:
            messagebox.showwarning(
                "Удаление товара",
                "Выберите товар в списке (щёлкните по строке), затем нажмите «Удалить товар».",
            )
            return
        from utils import is_product_in_orders

        if is_product_in_orders(self.sel):
            messagebox.showerror(
                "Удаление запрещено",
                "Товар присутствует в заказе и не может быть удалён.\n"
                "Сначала удалите товар из связанных заказов.",
            )
            return
        if not messagebox.askyesno("Подтверждение удаления", f"Удалить товар с артикулом {self.sel}?"):
            return
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM products WHERE article=?", (self.sel,))
        conn.commit()
        conn.close()
        self.sel = None
        self.refresh()

    def _orders(self):
        from order_list import OrdersWindow

        OrdersWindow(self.root, self.role)
