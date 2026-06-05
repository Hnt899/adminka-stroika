"""
Копирование ресурсов из папки import/ в images/ и data/.
Запуск: python setup_images.py
"""
from paths import ensure_dirs, install_resources
from db_manager import repair_product_photos


if __name__ == "__main__":
    ensure_dirs()
    install_resources()
    print("Ресурсы скопированы в images/ и data/.")
    try:
        repair_product_photos()
        print("Пути к фото в базе обновлены.")
    except Exception as exc:
        print(f"База не обновлена (запустите main.py): {exc}")
