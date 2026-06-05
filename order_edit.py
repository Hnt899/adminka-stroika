import tkinter as tk
from tkinter import messagebox, ttk

from db_manager import get_connection, get_order_statuses
from style import COLOR_BG, FONT, apply_style, btn, setup_ttk_styles
from utils import validate_date


class OrderEditForm(tk.Toplevel):
    def __init__(self, parent, on_done, order_number=None):
        super().__init__(parent)
        self.on_done = on_done
        self.order_number = order_number
        self.pickup_points = self._load_pickup_points()

        if order_number:
            self.title("Редактирование заказа | ООО «СтройМатериалы»")
        else:
            self.title("Добавление заказа | ООО «СтройМатериалы»")
        self.geometry("500x360")
        self.grab_set()
        apply_style(self)
        setup_ttk_styles(self)
        self.configure(bg=COLOR_BG)

        form = tk.Frame(self, bg=COLOR_BG, padx=16, pady=12)
        form.pack(fill=tk.BOTH, expand=True)

        self._label(form, "Артикул *")
        self.number_entry = tk.Entry(form, font=FONT)
        if order_number:
            self.number_entry.insert(0, order_number)
            self.number_entry.configure(state="readonly")
        self.number_entry.pack(fill=tk.X, pady=(0, 6))

        self._label(form, "Статус заказа *")
        self.status_box = ttk.Combobox(form, values=get_order_statuses(), state="readonly")
        self.status_box.pack(fill=tk.X, pady=(0, 6))

        self._label(form, "Адрес пункта выдачи *")
        self.pickup_box = ttk.Combobox(
            form,
            values=[f"{point_id} — {address}" for point_id, address in self.pickup_points],
            state="readonly",
        )
        self.pickup_box.pack(fill=tk.X, pady=(0, 6))

        self._label(form, "Дата заказа (ГГГГ-ММ-ДД) *")
        self.order_date_entry = tk.Entry(form, font=FONT)
        self.order_date_entry.pack(fill=tk.X, pady=(0, 6))

        self._label(form, "Дата выдачи (ГГГГ-ММ-ДД)")
        self.delivery_date_entry = tk.Entry(form, font=FONT)
        self.delivery_date_entry.pack(fill=tk.X, pady=(0, 6))

        buttons = tk.Frame(form, bg=COLOR_BG)
        buttons.pack(pady=12)
        btn(buttons, "Сохранить", self._save, primary=True).pack(side=tk.LEFT, padx=6)
        btn(buttons, "Назад", self.destroy).pack(side=tk.LEFT, padx=6)

        if order_number:
            self._load(order_number)

    def _label(self, parent, text):
        tk.Label(parent, text=text, font=FONT, bg=COLOR_BG).pack(anchor=tk.W)

    def _load_pickup_points(self):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, address FROM pickup_points ORDER BY id")
        rows = cursor.fetchall()
        conn.close()
        return rows

    def _load(self, number):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT status, pickup_point_id, order_date, delivery_date FROM orders WHERE order_number=?",
            (number,),
        )
        row = cursor.fetchone()
        conn.close()
        if not row:
            return
        status, pickup_id, order_date, delivery_date = row
        self.status_box.set(status or "Новый")
        self.order_date_entry.insert(0, order_date or "")
        self.delivery_date_entry.insert(0, delivery_date or "")
        for point_id, address in self.pickup_points:
            if point_id == pickup_id:
                self.pickup_box.set(f"{point_id} — {address}")

    def _save(self):
        number = self.number_entry.get().strip()
        if not number:
            messagebox.showerror(
                "Ошибка заполнения формы",
                "Поле «Артикул» обязательно.\nВведите номер заказа.",
                parent=self,
            )
            return

        order_date = self.order_date_entry.get().strip()
        ok, msg = validate_date(order_date)
        if not ok:
            messagebox.showerror("Ошибка даты заказа", msg, parent=self)
            return

        delivery_date = self.delivery_date_entry.get().strip()
        if delivery_date:
            ok, msg = validate_date(delivery_date)
            if not ok:
                messagebox.showerror("Ошибка даты выдачи", msg, parent=self)
                return

        pickup_value = self.pickup_box.get()
        if not pickup_value:
            messagebox.showerror(
                "Ошибка заполнения формы",
                "Выберите адрес пункта выдачи из списка.",
                parent=self,
            )
            return

        pickup_id = int(pickup_value.split("—", 1)[0].strip())
        status = self.status_box.get() or "Новый"

        conn = get_connection()
        cursor = conn.cursor()
        try:
            if self.order_number:
                cursor.execute(
                    """
                    UPDATE orders
                    SET status=?, pickup_point_id=?, order_date=?, delivery_date=?
                    WHERE order_number=?
                    """,
                    (status, pickup_id, order_date, delivery_date or None, number),
                )
            else:
                cursor.execute(
                    """
                    INSERT INTO orders (order_number, order_date, delivery_date, pickup_point_id, status)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (number, order_date, delivery_date or None, pickup_id, status),
                )
            conn.commit()
        except Exception as exc:
            messagebox.showerror(
                "Ошибка сохранения",
                f"Не удалось сохранить заказ:\n{exc}",
                parent=self,
            )
            return
        finally:
            conn.close()

        self.on_done()
        self.destroy()
        messagebox.showinfo("Сохранение", "Данные заказа успешно сохранены.")
