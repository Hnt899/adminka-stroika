import tkinter as tk
from tkinter import messagebox, ttk

from db_manager import get_connection
from order_edit import OrderEditForm
from roles import ADMIN_ROLES
from style import COLOR_BG, COLOR_PANEL, FONT_BOLD, apply_style, btn, setup_ttk_styles


class OrdersWindow(tk.Toplevel):
    def __init__(self, parent, role):
        super().__init__(parent)
        self.role = role
        self.is_admin = role in ADMIN_ROLES
        self.title("Заказы | ООО «СтройМатериалы»")
        self.geometry("900x460")
        self.grab_set()
        apply_style(self)
        setup_ttk_styles(self)
        self.configure(bg=COLOR_BG)

        header = tk.Frame(self, bg=COLOR_PANEL, height=42)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        tk.Label(header, text="Список заказов", font=FONT_BOLD, bg=COLOR_PANEL).pack(side=tk.LEFT, padx=14, pady=8)

        cols = ("article", "status", "address", "order_date", "delivery_date")
        self.tree = ttk.Treeview(self, columns=cols, show="headings", height=14)
        headings = (
            ("article", "Артикул", 90),
            ("status", "Статус", 120),
            ("address", "Адрес пункта выдачи", 280),
            ("order_date", "Дата заказа", 120),
            ("delivery_date", "Дата выдачи", 120),
        )
        for col_id, title, width in headings:
            self.tree.heading(col_id, text=title)
            self.tree.column(col_id, width=width)
        self.tree.pack(fill=tk.BOTH, expand=True, padx=12, pady=8)

        bar = tk.Frame(self, bg=COLOR_BG)
        bar.pack(pady=8)
        if self.is_admin:
            btn(bar, "Добавить заказ", self._new).pack(side=tk.LEFT, padx=4)
            btn(bar, "Редактировать заказ", self._edit).pack(side=tk.LEFT, padx=4)
            btn(bar, "Удалить заказ", self._remove).pack(side=tk.LEFT, padx=4)
            self.tree.bind("<ButtonRelease-1>", self._on_row_click)
        btn(bar, "Назад", self.destroy).pack(side=tk.LEFT, padx=4)
        self.refresh()

    def refresh(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT o.order_number, o.status, COALESCE(p.address, '—'),
                   o.order_date, o.delivery_date
            FROM orders o
            LEFT JOIN pickup_points p ON p.id = o.pickup_point_id
            ORDER BY CAST(o.order_number AS INTEGER)
            """
        )
        for row in cursor.fetchall():
            self.tree.insert("", tk.END, values=row)
        conn.close()

    def _selected_number(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning(
                "Выбор заказа",
                "Выберите заказ в списке (щёлкните по строке).",
                parent=self,
            )
            return None
        return str(self.tree.item(selected[0])["values"][0])

    def _on_row_click(self, event):
        row_id = self.tree.identify_row(event.y)
        if self.is_admin and row_id:
            self._edit()

    def _new(self):
        OrderEditForm(self, self.refresh)

    def _edit(self):
        number = self._selected_number()
        if number:
            OrderEditForm(self, self.refresh, number)

    def _remove(self):
        number = self._selected_number()
        if not number:
            return
        if not messagebox.askyesno(
            "Подтверждение удаления",
            f"Удалить заказ №{number}?\nЭто действие нельзя отменить.",
            parent=self,
        ):
            return
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM orders WHERE order_number=?", (number,))
        row = cursor.fetchone()
        if row:
            cursor.execute("DELETE FROM order_items WHERE order_id=?", (row[0],))
        cursor.execute("DELETE FROM orders WHERE order_number=?", (number,))
        conn.commit()
        conn.close()
        self.refresh()
