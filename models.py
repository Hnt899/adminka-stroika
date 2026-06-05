from db_manager import PRODUCT_SELECT, get_connection, save_product


class Product:
    @staticmethod
    def get_all():
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(PRODUCT_SELECT + " ORDER BY p.name")
        rows = cursor.fetchall()
        conn.close()
        return rows

    @staticmethod
    def get_by_article(article):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(PRODUCT_SELECT + " WHERE p.article=?", (article,))
        row = cursor.fetchone()
        conn.close()
        return row

    @staticmethod
    def save(article, name, unit, price, supplier, manufacturer, category,
             discount, stock, description, photo_path):
        return save_product(
            article, name, unit, price, supplier, manufacturer, category,
            discount, stock, description, photo_path,
        )

    @staticmethod
    def delete(article):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM products WHERE article=?", (article,))
        conn.commit()
        conn.close()


class User:
    @staticmethod
    def authenticate(login, password):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, role, full_name, login, password FROM users WHERE login=? AND password=?",
            (login, password),
        )
        row = cursor.fetchone()
        conn.close()
        return row
