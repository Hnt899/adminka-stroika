# ООО «СтройМатериалы» — ДЭ 09.02.07 (вариант В3)

## Структура проекта (что сдавать)

```
dem2-main/
├── *.py                 исходный код
├── database.sql         скрипт БД (3НФ)
├── construction.db      база с данными
├── requirements.txt
├── data/                Excel из Прил. 2
├── images/              иконки, picture.png, фото товаров
├── product_images/      фото, загруженные админом (может быть пустой)
├── ER_diagram.pdf       ER-диаграмма (ваша, из папки диаграммы)
├── flowchart.pdf        блок-схема (ваша, из папки диаграммы)
├── диаграммы/           исходники: ER PDF, flowchart.png/pdf, diagram.json
├── screenshots.docx     скриншоты работы
├── dist/StroiMaterialy.exe
├── LOGINS.txt           логины для проверки
└── start.bat            быстрый запуск
```

## Установка и запуск

```bash
pip install -r requirements.txt
python main.py
```

Или двойной клик по `start.bat`.

Полный переимпорт данных из Excel:

```bash
python main.py --reimport
```

## Ресурсы (фото и Excel)

Все ресурсы из **Прил. 2** лежат в:

- `data/` — Tovar.xlsx, user_import.xlsx, Заказ_import.xlsx, Пункты выдачи_import.xlsx
- `images/` — picture.png, icon.ico, фото товаров

Приложение читает файлы из этих папок. Дублирующие папки не нужны.

`product_images/` — только для новых фото, которые администратор загружает в форме товара.

## Логины

См. `LOGINS.txt` или `data/user_import.xlsx`.

| Роль | Логин | Пароль |
|------|-------|--------|
| Администратор | 94d5ous@gmail.com | uzWC67 |
| Менеджер | 1diph5e@tutanota.com | 8ntwUp |
| Клиент | 5d4zbu@tutanota.com | rwVDh9 |
| Гость | кнопка «Каталог для гостя» | — |

## Сборка exe

```bash
build_exe.bat
```

Результат: `dist/StroiMaterialy.exe`

## Скачать с GitHub (Git Bash на экзамене)

```bash
git clone https://github.com/Hnt899/stroimaterialy-dem.git
cd stroimaterialy-dem
```

Запуск без Python:

```bash
./dist/StroiMaterialy.exe
```

Или с Python:

```bash
pip install -r requirements.txt
python main.py
```

## Вспомогательные скрипты (не обязательны для сдачи)

- `generate_docs.py` — шаблоны PDF/docx
- `setup_images.py` — проверка путей к фото
- `seed_demo_data.py` — демо-данные, если нет Excel
