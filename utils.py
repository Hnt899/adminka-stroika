import os
from datetime import datetime

from PIL import Image
from tkinter import messagebox

from paths import IMAGES_DIR, PLACEHOLDER_IMAGE, PRODUCT_IMAGES_DIR


def validate_price(price):
    try:
        price_float = float(str(price).replace(",", "."))
        if price_float < 0:
            return False, "Цена не может быть отрицательной. Введите число ≥ 0."
        return True, ""
    except ValueError:
        return False, "Введите корректное число в поле «Цена»."


def validate_stock(stock):
    try:
        stock_int = int(stock)
        if stock_int < 0:
            return False, "Количество на складе не может быть отрицательным."
        return True, ""
    except ValueError:
        return False, "Введите целое число в поле «Количество на складе»."


def validate_discount(discount):
    try:
        discount_int = int(discount)
        if discount_int < 0 or discount_int > 100:
            return False, "Скидка должна быть от 0 до 100 процентов."
        return True, ""
    except ValueError:
        return False, "Введите целое число в поле «Скидка»."


def validate_date(date_str):
    patterns = ["%Y-%m-%d", "%d.%m.%Y", "%Y.%m.%d", "%d/%m/%Y"]
    for pattern in patterns:
        try:
            datetime.strptime(date_str, pattern)
            return True, ""
        except ValueError:
            continue
    return False, "Введите дату в формате ГГГГ-ММ-ДД (например, 2026-06-05)."


def resize_image_exact(image_path, output_path, size=(300, 200)):
    try:
        img = Image.open(image_path)
        img = img.resize(size, Image.Resampling.LANCZOS)
        img.save(output_path)
        return True
    except OSError:
        return False


def delete_old_image(image_path):
    if not image_path or not os.path.exists(image_path):
        return
    norm = os.path.normpath(image_path)
    protected = {
        os.path.normpath(PLACEHOLDER_IMAGE),
        os.path.normpath(os.path.join(IMAGES_DIR, "icon.ico")),
        os.path.normpath(os.path.join(IMAGES_DIR, "icon.png")),
        os.path.normpath(os.path.join(IMAGES_DIR, "icon.jpg")),
    }
    if norm in protected:
        return
    allowed_roots = (
        os.path.normpath(PRODUCT_IMAGES_DIR),
        os.path.normpath(IMAGES_DIR),
    )
    if not any(norm.startswith(root) for root in allowed_roots):
        return
    try:
        os.remove(image_path)
    except OSError:
        pass


def matches_search(query, row):
    needle = (query or "").strip().casefold()
    if not needle:
        return True
    article, name, category, description, manufacturer, supplier, unit = (
        row[0], row[1], row[2], row[3], row[4], row[5], row[7]
    )
    for field in (name, category, description, manufacturer, supplier, article, unit):
        if needle in (str(field) if field is not None else "").casefold():
            return True
    return False


def is_product_in_orders(article):
    from db_manager import get_connection

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM order_items WHERE product_article=?", (article,))
    count = cursor.fetchone()[0]
    conn.close()
    return count > 0


def show_error(parent, title, message):
    messagebox.showerror(title, message, parent=parent)


def show_warning(parent, title, message):
    messagebox.showwarning(title, message, parent=parent)


def show_info(parent, title, message):
    messagebox.showinfo(title, message, parent=parent)
