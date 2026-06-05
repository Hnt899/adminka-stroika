"""
Создаёт демонстрационные файлы data/ и images/, если ресурсы import отсутствуют.
Запуск: python seed_demo_data.py
"""
import os

import pandas as pd
from PIL import Image, ImageDraw

from paths import DATA_DIR, IMAGES_DIR, PLACEHOLDER_IMAGE, ensure_dirs


def _save_placeholder():
    img = Image.new("RGB", (300, 200), color="#e8e8e8")
    draw = ImageDraw.Draw(img)
    draw.rectangle((90, 60, 210, 140), outline="#aaaaaa", width=2)
    draw.text((115, 95), "Нет фото", fill="#666666")
    img.save(PLACEHOLDER_IMAGE)


def seed():
    ensure_dirs()
    _save_placeholder()

    tovar = os.path.join(DATA_DIR, "Tovar.xlsx")
    if not os.path.exists(tovar):
        pd.DataFrame([
            {
                "Артикул": "1",
                "Наименование товара": "Сайдинг серый",
                "Категория товара": "Фасад",
                "Описание товара": "Виниловый сайдинг для наружной отделки",
                "Производитель": "СтройПласт",
                "Поставщик": "ООО Снаб",
                "Цена": 450.0,
                "Единица измерения": "шт.",
                "Кол-во на складе": 25,
                "Действующая скидка": 15,
                "Фото": "1.jpg",
            },
            {
                "Артикул": "2",
                "Наименование товара": "Утеплитель",
                "Категория товара": "Изоляция",
                "Описание товара": "Минеральная вата 50 мм",
                "Производитель": "ТеплоДом",
                "Поставщик": "Склад №1",
                "Цена": 320.5,
                "Единица измерения": "уп.",
                "Кол-во на складе": 0,
                "Действующая скидка": 0,
                "Фото": None,
            },
        ]).to_excel(tovar, index=False)

    users = os.path.join(DATA_DIR, "user_import.xlsx")
    if not os.path.exists(users):
        pd.DataFrame([
            {"Роль сотрудника": "Менеджер", "ФИО": "Иванов Иван Иванович", "Логин": "manager@test.ru", "Пароль": "manager"},
            {"Роль сотрудника": "Администратор", "ФИО": "Петров Пётр Петрович", "Логин": "admin@test.ru", "Пароль": "admin"},
            {"Роль сотрудника": "Авторизованный клиент", "ФИО": "Сидоров Сидор Сидорович", "Логин": "client@test.ru", "Пароль": "client"},
        ]).to_excel(users, index=False)

    points = os.path.join(DATA_DIR, "Пункты выдачи_import.xlsx")
    if not os.path.exists(points):
        pd.DataFrame([
            ["г.", "Москва", "ул. Ленина", "1"],
            ["г.", "Москва", "ул. Мира", "10"],
        ]).to_excel(points, index=False, header=False)

    orders = os.path.join(DATA_DIR, "Заказ_import.xlsx")
    if not os.path.exists(orders):
        pd.DataFrame([
            {
                "Номер заказа": 1,
                "Артикул заказа": "1, 2",
                "Дата заказа": "2026-01-10",
                "Дата доставки": "2026-01-15",
                "Адрес пункта выдачи": 1,
                "ФИО авторизированного клиента": "Сидоров С.С.",
                "Код для получения": 123,
                "Статус заказа": "Новый",
            }
        ]).to_excel(orders, index=False)

    photo = os.path.join(IMAGES_DIR, "1.jpg")
    if not os.path.exists(photo):
        img = Image.new("RGB", (300, 200), color="#b0b0b0")
        img.save(photo)

    print("Демонстрационные данные созданы в data/ и images/.")


if __name__ == "__main__":
    seed()
