import os
import tkinter as tk
from datetime import datetime
from tkinter import filedialog, messagebox, ttk

from PIL import Image, ImageTk

from db_manager import get_lookup_values, get_product_row, save_product
from paths import PLACEHOLDER_IMAGE, PRODUCT_IMAGES_DIR, resolve_photo_path
from style import COLOR_BG, FONT, apply_style, btn, setup_ttk_styles
from utils import delete_old_image, resize_image_exact, validate_discount, validate_price, validate_stock


class ProductEditForm(tk.Toplevel):
    def __init__(self, parent, on_done, article=None):
        super().__init__(parent)
        self.on_done = on_done
        self.article = article
        self.photo = None
        self._old_photo = None
        self._preview_img = None

        from product_list import ProductListWindow

        ProductListWindow._editor = self

        if article:
            self.title("Редактирование товара | ООО «СтройМатериалы»")
        else:
            self.title("Добавление товара | ООО «СтройМатериалы»")
        self.geometry("540x640")
        self.minsize(520, 560)
        self.grab_set()
        self.protocol("WM_DELETE_WINDOW", self._close)
        apply_style(self)
        setup_ttk_styles(self)
        self.configure(bg=COLOR_BG)

        root_frame = tk.Frame(self, bg=COLOR_BG)
        root_frame.pack(fill=tk.BOTH, expand=True)

        footer = tk.Frame(root_frame, bg=COLOR_BG, pady=10, padx=18)
        footer.pack(side=tk.BOTTOM, fill=tk.X)
        save_label = "Сохранить" if article else "Добавить товар"
        btn(footer, save_label, self._save, primary=True).pack(side=tk.LEFT, padx=6)
        btn(footer, "Назад", self._close).pack(side=tk.LEFT, padx=6)

        scroll_wrap = tk.Frame(root_frame, bg=COLOR_BG)
        scroll_wrap.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        canvas = tk.Canvas(scroll_wrap, bg=COLOR_BG, highlightthickness=0)
        scrollbar = ttk.Scrollbar(scroll_wrap, orient=tk.VERTICAL, command=canvas.yview)
        form = tk.Frame(canvas, bg=COLOR_BG, padx=18, pady=12)
        form.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=form, anchor="nw", width=500)
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        canvas.bind_all("<MouseWheel>", lambda e: canvas.yview_scroll(int(-e.delta / 120), "units"))
        self._scroll_canvas = canvas

        if article:
            id_frame = tk.Frame(form, bg=COLOR_BG)
            id_frame.pack(fill=tk.X, pady=(0, 8))
            tk.Label(id_frame, text="Артикул:", font=FONT, bg=COLOR_BG).pack(side=tk.LEFT)
            self.id_entry = tk.Entry(id_frame, font=FONT, state="readonly", width=20)
            self.id_entry.pack(side=tk.LEFT, padx=6)

        self._label(form, "Наименование товара *")
        self.name_entry = tk.Entry(form, width=42, font=FONT)
        self.name_entry.pack(fill=tk.X, pady=(0, 6))

        self._label(form, "Категория товара")
        self.category_box = ttk.Combobox(form, values=get_lookup_values("categories"), width=40)
        self.category_box.pack(fill=tk.X, pady=(0, 6))

        self._label(form, "Описание товара")
        self.desc_text = tk.Text(form, height=4, width=42, font=FONT)
        self.desc_text.pack(fill=tk.X, pady=(0, 6))

        row = tk.Frame(form, bg=COLOR_BG)
        row.pack(fill=tk.X)
        left = tk.Frame(row, bg=COLOR_BG)
        left.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 4))
        right = tk.Frame(row, bg=COLOR_BG)
        right.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(4, 0))

        self._label(left, "Производитель")
        self.manufacturer_box = ttk.Combobox(left, values=get_lookup_values("manufacturers"))
        self.manufacturer_box.pack(fill=tk.X)

        self._label(right, "Поставщик")
        self.supplier_entry = tk.Entry(right, font=FONT)
        self.supplier_entry.pack(fill=tk.X)

        self._label(form, "Цена")
        self.price_entry = tk.Entry(form, font=FONT)
        self.price_entry.pack(fill=tk.X, pady=(0, 6))

        self._label(form, "Единица измерения")
        self.unit_entry = tk.Entry(form, font=FONT)
        self.unit_entry.insert(0, "шт.")
        self.unit_entry.pack(fill=tk.X, pady=(0, 6))

        self._label(form, "Количество на складе")
        self.stock_entry = tk.Entry(form, font=FONT)
        self.stock_entry.pack(fill=tk.X, pady=(0, 6))

        self._label(form, "Действующая скидка, %")
        self.discount_entry = tk.Entry(form, font=FONT)
        self.discount_entry.insert(0, "0")
        self.discount_entry.pack(fill=tk.X, pady=(0, 6))

        self.preview = tk.Label(form, bg=COLOR_BG)
        self.preview.pack(pady=6)
        btn(form, "Загрузить фото", self._pick_photo).pack(pady=(0, 8))

        if article:
            self._load(article)
        self._preview()

    def _label(self, parent, text):
        tk.Label(parent, text=text, font=FONT, bg=COLOR_BG).pack(anchor=tk.W)

    def _load(self, article):
        row = get_product_row(article)
        if not row:
            return
        _, name, category, description, manufacturer, supplier, price, unit, stock, discount, photo = row
        self.id_entry.configure(state="normal")
        self.id_entry.insert(0, article)
        self.id_entry.configure(state="readonly")
        self.name_entry.insert(0, name)
        self.category_box.set(category or "")
        self.desc_text.insert("1.0", description or "")
        self.manufacturer_box.set(manufacturer or "")
        self.supplier_entry.insert(0, supplier or "")
        self.price_entry.insert(0, str(price))
        self.unit_entry.delete(0, tk.END)
        self.unit_entry.insert(0, unit or "шт.")
        self.stock_entry.insert(0, str(stock))
        self.discount_entry.delete(0, tk.END)
        self.discount_entry.insert(0, str(discount))
        self.photo = photo
        self._old_photo = photo

    def _preview(self):
        path = resolve_photo_path(self.photo, article=self.article)
        if not path:
            path = PLACEHOLDER_IMAGE
        try:
            image = Image.open(path)
            image.thumbnail((220, 150), Image.Resampling.LANCZOS)
            self._preview_img = ImageTk.PhotoImage(image)
            self.preview.configure(image=self._preview_img, text="")
        except OSError:
            self.preview.configure(text="Изображение недоступно", image="")

    def _pick_photo(self):
        path = filedialog.askopenfilename(filetypes=[("Изображения", "*.jpg *.jpeg *.png")])
        if not path:
            return
        os.makedirs(PRODUCT_IMAGES_DIR, exist_ok=True)
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        base = os.path.splitext(os.path.basename(path))[0]
        ext = os.path.splitext(path)[1].lower() or ".jpg"
        dest = os.path.join(PRODUCT_IMAGES_DIR, f"{base}_{stamp}{ext}")
        if not resize_image_exact(path, dest):
            messagebox.showerror(
                "Ошибка загрузки фото",
                "Не удалось обработать изображение.\nВыберите файл JPG или PNG.",
                parent=self,
            )
            return
        if self.photo and self.photo != self._old_photo:
            delete_old_image(self.photo)
        self.photo = dest
        self._preview()

    def _save(self):
        name = self.name_entry.get().strip()
        if not name:
            messagebox.showerror(
                "Ошибка заполнения формы",
                "Поле «Наименование товара» обязательно.\nВведите название и повторите сохранение.",
                parent=self,
            )
            return

        ok, msg = validate_price(self.price_entry.get())
        if not ok:
            messagebox.showerror("Ошибка ввода цены", msg + "\nИсправьте значение и сохраните.", parent=self)
            return

        ok, msg = validate_stock(self.stock_entry.get())
        if not ok:
            messagebox.showerror("Ошибка ввода количества", msg, parent=self)
            return

        ok, msg = validate_discount(self.discount_entry.get())
        if not ok:
            messagebox.showerror("Ошибка ввода скидки", msg, parent=self)
            return

        price = float(self.price_entry.get().replace(",", "."))
        stock = int(self.stock_entry.get())
        discount = int(self.discount_entry.get())

        if self.article and self._old_photo and self.photo != self._old_photo:
            delete_old_image(self._old_photo)

        try:
            save_product(
                self.article,
                name,
                self.unit_entry.get().strip() or "шт.",
                price,
                self.supplier_entry.get().strip(),
                self.manufacturer_box.get().strip(),
                self.category_box.get().strip(),
                discount,
                stock,
                self.desc_text.get("1.0", tk.END).strip(),
                self.photo,
            )
        except Exception as exc:
            messagebox.showerror(
                "Ошибка сохранения",
                f"Не удалось сохранить товар:\n{exc}\nПроверьте данные и повторите попытку.",
                parent=self,
            )
            return

        self.on_done()
        self._close()
        messagebox.showinfo("Сохранение", "Данные товара успешно сохранены.")

    def _close(self):
        self._scroll_canvas.unbind_all("<MouseWheel>")
        from product_list import ProductListWindow

        ProductListWindow._editor = None
        self.destroy()
