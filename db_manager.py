import os
import re
import sqlite3
from datetime import datetime

import pandas as pd

from paths import BASE_DIR, find_data_file, resolve_photo_path

DB_NAME = os.path.join(BASE_DIR, "construction.db")
SQL_SCRIPT = os.path.join(BASE_DIR, "database.sql")

PRODUCT_SELECT = """
SELECT p.article, p.name, COALESCE(c.name, ''), p.description,
       COALESCE(m.name, ''), COALESCE(s.name, ''),
       p.price, p.unit, p.stock, p.discount, p.photo_path
FROM products p
LEFT JOIN categories c ON p.category_id = c.id
LEFT JOIN manufacturers m ON p.manufacturer_id = m.id
LEFT JOIN suppliers s ON p.supplier_id = s.id
"""


def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def _format_date(value):
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return None
    if hasattr(value, "strftime"):
        return value.strftime("%Y-%m-%d")
    text = str(value).strip()
    for fmt in ("%d.%m.%Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(text, fmt).strftime("%Y-%m-%d")
        except ValueError:
            continue
    return text


def _get_or_create(cursor, table, name):
    name = str(name).strip() if name else ""
    if not name:
        return None
    cursor.execute(f"SELECT id FROM {table} WHERE name=?", (name,))
    row = cursor.fetchone()
    if row:
        return row[0]
    cursor.execute(f"INSERT INTO {table} (name) VALUES (?)", (name,))
    return cursor.lastrowid


def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    if os.path.exists(SQL_SCRIPT):
        with open(SQL_SCRIPT, encoding="utf-8") as fh:
            cursor.executescript(fh.read())
    else:
        cursor.executescript(
            """
            CREATE TABLE IF NOT EXISTS categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL UNIQUE);
            CREATE TABLE IF NOT EXISTS manufacturers (
                id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL UNIQUE);
            CREATE TABLE IF NOT EXISTS suppliers (
                id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL UNIQUE);
            CREATE TABLE IF NOT EXISTS products (
                article TEXT PRIMARY KEY, name TEXT NOT NULL, unit TEXT, price REAL,
                supplier_id INTEGER, manufacturer_id INTEGER, category_id INTEGER,
                discount INTEGER DEFAULT 0, stock INTEGER DEFAULT 0,
                description TEXT, photo_path TEXT,
                FOREIGN KEY (supplier_id) REFERENCES suppliers(id),
                FOREIGN KEY (manufacturer_id) REFERENCES manufacturers(id),
                FOREIGN KEY (category_id) REFERENCES categories(id));
            CREATE TABLE IF NOT EXISTS pickup_points (
                id INTEGER PRIMARY KEY AUTOINCREMENT, address TEXT UNIQUE NOT NULL);
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT, role TEXT NOT NULL,
                full_name TEXT NOT NULL, login TEXT UNIQUE NOT NULL, password TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT, order_number TEXT UNIQUE NOT NULL,
                order_date TEXT, delivery_date TEXT, pickup_point_id INTEGER,
                client_full_name TEXT, pickup_code TEXT, status TEXT,
                FOREIGN KEY (pickup_point_id) REFERENCES pickup_points(id));
            CREATE TABLE IF NOT EXISTS order_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT, order_id INTEGER NOT NULL,
                product_article TEXT NOT NULL, quantity INTEGER NOT NULL,
                FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE,
                FOREIGN KEY (product_article) REFERENCES products(article));
            """
        )
    conn.commit()
    conn.close()


def import_products():
    path = find_data_file("Tovar.xlsx", "tovar.xlsx")
    if not path:
        return
    df = pd.read_excel(path)
    conn = get_connection()
    cursor = conn.cursor()
    for _, row in df.iterrows():
        art = str(row["Артикул"]).strip()
        category_id = _get_or_create(cursor, "categories", row["Категория товара"])
        manufacturer_id = _get_or_create(cursor, "manufacturers", row["Производитель"])
        supplier_id = _get_or_create(cursor, "suppliers", row["Поставщик"])
        photo = row["Фото"] if pd.notna(row.get("Фото")) else None
        cursor.execute(
            """
            INSERT OR REPLACE INTO products (
                article, name, unit, price, supplier_id, manufacturer_id, category_id,
                discount, stock, description, photo_path
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                art,
                str(row["Наименование товара"]),
                str(row["Единица измерения"]),
                float(row["Цена"]),
                supplier_id,
                manufacturer_id,
                category_id,
                int(row["Действующая скидка"]),
                int(row["Кол-во на складе"]),
                str(row["Описание товара"]),
                resolve_photo_path(photo, article=art),
            ),
        )
    conn.commit()
    conn.close()


def import_users():
    path = find_data_file("user_import.xlsx")
    if not path:
        return
    df = pd.read_excel(path)
    conn = get_connection()
    cursor = conn.cursor()
    for _, row in df.iterrows():
        cursor.execute(
            "INSERT OR REPLACE INTO users (role, full_name, login, password) VALUES (?, ?, ?, ?)",
            (
                str(row["Роль сотрудника"]),
                str(row["ФИО"]),
                str(row["Логин"]),
                str(row["Пароль"]),
            ),
        )
    conn.commit()
    conn.close()


def import_pickup_points():
    path = find_data_file("Пункты выдачи_import.xlsx")
    if not path:
        return
    df = pd.read_excel(path, header=None)
    conn = get_connection()
    cursor = conn.cursor()
    for _, row in df.iterrows():
        parts = [str(row[i]).strip() for i in range(len(row)) if pd.notna(row[i])]
        if parts:
            cursor.execute(
                "INSERT OR IGNORE INTO pickup_points (address) VALUES (?)",
                (", ".join(parts),),
            )
    conn.commit()
    conn.close()


def import_orders():
    path = find_data_file("Заказ_import.xlsx")
    if not path:
        return
    df = pd.read_excel(path)
    conn = get_connection()
    cursor = conn.cursor()
    for _, row in df.iterrows():
        num = str(row["Номер заказа"]).strip()
        cursor.execute(
            """
            INSERT OR REPLACE INTO orders (
                order_number, order_date, delivery_date, pickup_point_id,
                client_full_name, pickup_code, status
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                num,
                _format_date(row["Дата заказа"]),
                _format_date(row["Дата доставки"]),
                int(row["Адрес пункта выдачи"]),
                str(row["ФИО авторизированного клиента"]),
                str(row["Код для получения"]),
                str(row["Статус заказа"]).strip(),
            ),
        )
        cursor.execute("SELECT id FROM orders WHERE order_number=?", (num,))
        oid = cursor.fetchone()[0]
        cursor.execute("DELETE FROM order_items WHERE order_id=?", (oid,))
        parts = [p.strip() for p in str(row["Артикул заказа"]).split(",")]
        for i in range(0, len(parts) - 1, 2):
            art = parts[i]
            qty = int(parts[i + 1])
            cursor.execute("SELECT 1 FROM products WHERE article=?", (art,))
            if cursor.fetchone():
                cursor.execute(
                    "INSERT INTO order_items (order_id, product_article, quantity) VALUES (?, ?, ?)",
                    (oid, art, qty),
                )
    conn.commit()
    conn.close()


def repair_product_photos():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT article, photo_path FROM products")
    for art, photo in cursor.fetchall():
        cursor.execute(
            "UPDATE products SET photo_path=? WHERE article=?",
            (resolve_photo_path(photo, article=art), art),
        )
    conn.commit()
    conn.close()


def import_all_data():
    import_products()
    import_users()
    import_pickup_points()
    import_orders()
    repair_product_photos()


def database_is_empty():
    if not os.path.exists(DB_NAME):
        return True
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM products")
    count = cursor.fetchone()[0]
    conn.close()
    return count == 0


def generate_new_article():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT article FROM products")
    exist = {row[0] for row in cursor.fetchall()}
    conn.close()
    nums = [int(a) for a in exist if re.fullmatch(r"\d+", a)]
    if nums:
        return str(max(nums) + 1)
    return str(len(exist) + 1)


def get_lookup_values(table):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(f"SELECT name FROM {table} WHERE name IS NOT NULL AND name != '' ORDER BY name")
    values = [row[0] for row in cursor.fetchall()]
    conn.close()
    return values


def get_product_row(article):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(PRODUCT_SELECT + " WHERE p.article=?", (article,))
    row = cursor.fetchone()
    conn.close()
    return row


def save_product(article, name, unit, price, supplier, manufacturer, category,
                 discount, stock, description, photo_path):
    conn = get_connection()
    cursor = conn.cursor()
    supplier_id = _get_or_create(cursor, "suppliers", supplier)
    manufacturer_id = _get_or_create(cursor, "manufacturers", manufacturer)
    category_id = _get_or_create(cursor, "categories", category)
    if article:
        cursor.execute(
            """
            UPDATE products SET name=?, unit=?, price=?, supplier_id=?, manufacturer_id=?,
            category_id=?, discount=?, stock=?, description=?, photo_path=? WHERE article=?
            """,
            (
                name, unit, price, supplier_id, manufacturer_id, category_id,
                discount, stock, description, photo_path, article,
            ),
        )
    else:
        article = generate_new_article()
        cursor.execute(
            """
            INSERT INTO products (
                article, name, unit, price, supplier_id, manufacturer_id, category_id,
                discount, stock, description, photo_path
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                article, name, unit, price, supplier_id, manufacturer_id, category_id,
                discount, stock, description, photo_path,
            ),
        )
    conn.commit()
    conn.close()
    return article


def get_order_statuses():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT DISTINCT status FROM orders WHERE status IS NOT NULL AND status != ''")
    values = [row[0] for row in cursor.fetchall()]
    conn.close()
    base = ["Новый", "Завершен"]
    for item in values:
        if item not in base:
            base.append(item)
    return base
