"""
Генерация обязательных документов: ER_diagram.pdf, flowchart.pdf, screenshots.docx
Запуск: python generate_docs.py
"""
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def create_er_diagram():
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.lib.units import mm
    from reportlab.pdfgen import canvas

    path = os.path.join(BASE_DIR, "ER_diagram.pdf")
    c = canvas.Canvas(path, pagesize=landscape(A4))
    width, height = landscape(A4)

    c.setFont("Helvetica-Bold", 16)
    c.drawString(30, height - 40, "ER-диаграмма БД — ООО «СтройМатериалы»")

    tables = [
        ("categories", 30, 420, ["id PK", "name"]),
        ("manufacturers", 180, 420, ["id PK", "name"]),
        ("suppliers", 330, 420, ["id PK", "name"]),
        ("products", 500, 380, ["article PK", "name", "price", "unit", "discount", "stock", "photo_path", "category_id FK", "manufacturer_id FK", "supplier_id FK"]),
        ("pickup_points", 30, 220, ["id PK", "address"]),
        ("users", 220, 220, ["id PK", "role", "full_name", "login", "password"]),
        ("orders", 430, 220, ["id PK", "order_number", "order_date", "delivery_date", "status", "pickup_point_id FK"]),
        ("order_items", 680, 220, ["id PK", "order_id FK", "product_article FK", "quantity"]),
    ]

    for title, x, y, fields in tables:
        box_h = 28 + len(fields) * 14
        c.setStrokeColor(colors.HexColor("#B8860B"))
        c.setFillColor(colors.HexColor("#DAA520"))
        c.rect(x, y - box_h, 150, box_h, fill=1, stroke=1)
        c.setFillColor(colors.black)
        c.setFont("Helvetica-Bold", 10)
        c.drawString(x + 6, y - 16, title)
        c.setFont("Helvetica", 8)
        for i, field in enumerate(fields):
            c.drawString(x + 6, y - 32 - i * 14, field)

    links = [
        ((155, 400), (500, 430), "category_id"),
        ((305, 400), (560, 450), "manufacturer_id"),
        ((455, 400), (620, 470), "supplier_id"),
        ((105, 220), (500, 300), "pickup_point_id"),
        ((580, 220), (680, 250), "order_id"),
        ((650, 380), (730, 280), "product_article"),
    ]
    for start, end, label in links:
        c.setStrokeColor(colors.black)
        c.line(start[0], start[1], end[0], end[1])
        c.setFont("Helvetica", 7)
        c.drawString((start[0] + end[0]) / 2, (start[1] + end[1]) / 2, label)

    c.setFont("Helvetica", 9)
    c.drawString(30, 30, "3НФ, ссылочная целостность, PK/FK")
    c.save()
    return path


def create_flowchart():
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen import canvas

    path = os.path.join(BASE_DIR, "flowchart.pdf")
    c = canvas.Canvas(path, pagesize=A4)
    width, height = A4

    c.setFont("Helvetica-Bold", 14)
    c.drawString(40, height - 40, "Блок-схема приложения (ГОСТ 19.701-90)")

    def oval(x, y, text):
        c.setStrokeColor(colors.black)
        c.ellipse(x, y, x + 140, y + 36, stroke=1, fill=0)
        c.setFont("Helvetica", 9)
        c.drawCentredString(x + 70, y + 14, text)

    def rect(x, y, text):
        c.rect(x, y, 180, 40, stroke=1, fill=0)
        c.setFont("Helvetica", 9)
        c.drawCentredString(x + 90, y + 16, text)

    def diamond(x, y, text):
        points = [x + 70, y + 50, x + 140, y + 25, x + 70, y, x, y + 25]
        p = c.beginPath()
        p.moveTo(*points[0:2])
        for i in range(2, len(points), 2):
            p.lineTo(points[i], points[i + 1])
        p.close()
        c.drawPath(p, stroke=1, fill=0)
        c.drawCentredString(x + 70, y + 20, text)

    oval(220, height - 90, "НАЧАЛО")
    c.line(290, height - 90, 290, height - 120)
    rect(200, height - 160, "Окно входа")
    c.line(290, height - 160, 290, height - 190)
    diamond(200, height - 240, "Авторизация?")
    c.line(200, height - 215, 120, height - 215)
    c.line(120, height - 215, 120, height - 280)
    rect(30, height - 320, "Роль: гость")
    c.line(340, height - 215, 420, height - 215)
    c.line(420, height - 215, 420, height - 280)
    rect(330, height - 320, "Роль из БД")
    c.line(120, height - 320, 120, height - 360)
    c.line(420, height - 320, 420, height - 360)
    c.line(120, height - 360, 290, height - 360)
    c.line(420, height - 360, 290, height - 360)
    c.line(290, height - 360, 290, height - 390)
    rect(200, height - 430, "Список товаров")
    c.line(290, height - 430, 290, height - 460)
    diamond(200, height - 510, "Менеджер/Админ?")
    c.line(200, height - 485, 120, height - 485)
    c.line(120, height - 485, 120, height - 540)
    rect(30, height - 580, "Поиск/фильтр/сорт.")
    c.line(340, height - 485, 420, height - 485)
    c.line(420, height - 485, 420, height - 540)
    rect(330, height - 580, "Заказы / CRUD")
    c.line(290, height - 580, 290, height - 620)
    rect(200, height - 660, "Выход на экран входа")
    c.line(290, height - 660, 290, height - 690)
    oval(220, height - 730, "КОНЕЦ")

    c.save()
    return path


def create_screenshots_docx():
    from docx import Document
    from docx.shared import Pt

    path = os.path.join(BASE_DIR, "screenshots.docx")
    doc = Document()
    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(11)

    doc.add_heading("Скриншоты работы системы — ООО «СтройМатериалы»", 0)
    sections = [
        "Окно входа с логотипом компании",
        "Просмотр товаров в роли гостя",
        "Просмотр товаров авторизованным клиентом (ФИО в правом верхнем углу)",
        "Список товаров менеджера с поиском, фильтром и сортировкой",
        "Подсветка строк: скидка >12% (#F4A460), отсутствие товара (голубой фон)",
        "Форма добавления/редактирования товара (администратор)",
        "Сообщение об ошибке при попытке удалить товар из заказа",
        "Список заказов (менеджер/администратор)",
        "Форма добавления/редактирования заказа (администратор)",
    ]
    for i, title in enumerate(sections, 1):
        doc.add_heading(f"{i}. {title}", level=2)
        doc.add_paragraph("Вставьте скриншот после запуска приложения: python main.py")
        doc.add_paragraph("")

    doc.save(path)
    return path


def main():
    er = create_er_diagram()
    flow = create_flowchart()
    docx = create_screenshots_docx()
    print(f"Создано: {er}")
    print(f"Создано: {flow}")
    print(f"Создано: {docx}")


if __name__ == "__main__":
    main()
