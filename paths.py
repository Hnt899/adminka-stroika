import os
import shutil

try:
    from PIL import Image, ImageDraw
except ImportError:
    Image = None
    ImageDraw = None

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
IMPORT_DIR = os.path.join(BASE_DIR, "import")
IMAGES_DIR = os.path.join(BASE_DIR, "images")
PRODUCT_IMAGES_DIR = os.path.join(BASE_DIR, "product_images")
PLACEHOLDER_IMAGE = os.path.join(IMAGES_DIR, "picture.png")

IMAGE_EXT = {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".ico", ".webp"}


def ensure_dirs():
    os.makedirs(DATA_DIR, exist_ok=True)
    os.makedirs(IMPORT_DIR, exist_ok=True)
    os.makedirs(IMAGES_DIR, exist_ok=True)
    os.makedirs(PRODUCT_IMAGES_DIR, exist_ok=True)


def ensure_images_dir():
    ensure_dirs()
    if os.path.exists(PLACEHOLDER_IMAGE):
        return PLACEHOLDER_IMAGE
    if Image is None:
        return None
    img = Image.new("RGB", (300, 200), color="#e8e8e8")
    draw = ImageDraw.Draw(img)
    draw.rectangle((110, 70, 190, 130), outline="#aaaaaa", width=2)
    draw.text((118, 88), "Нет фото", fill="#888888")
    img.save(PLACEHOLDER_IMAGE)
    return PLACEHOLDER_IMAGE


def find_data_file(*candidates):
    for folder in (DATA_DIR, IMPORT_DIR):
        if not os.path.isdir(folder):
            continue
        for name in candidates:
            path = os.path.join(folder, name)
            if os.path.exists(path):
                return path
    return None


def install_resources():
    ensure_dirs()
    data_names = (
        "Tovar.xlsx",
        "tovar.xlsx",
        "user_import.xlsx",
        "Заказ_import.xlsx",
        "Пункты выдачи_import.xlsx",
    )
    for folder in (IMPORT_DIR, DATA_DIR):
        if not os.path.isdir(folder):
            continue
        for name in os.listdir(folder):
            src = os.path.join(folder, name)
            if not os.path.isfile(src):
                continue
            ext = os.path.splitext(name)[1].lower()
            if name in data_names or name.endswith(".xlsx"):
                dest = os.path.join(DATA_DIR, name)
                if not os.path.exists(dest):
                    shutil.copy2(src, dest)
            elif ext in IMAGE_EXT:
                dest = os.path.join(IMAGES_DIR, name)
                if not os.path.exists(dest):
                    shutil.copy2(src, dest)


def _find_in_folders(*names):
    for folder in (PRODUCT_IMAGES_DIR, IMAGES_DIR, IMPORT_DIR, DATA_DIR, BASE_DIR):
        if not os.path.isdir(folder):
            continue
        for name in names:
            if not name:
                continue
            stem = os.path.splitext(str(name))[0]
            for ext in (".jpg", ".jpeg", ".png", ".JPG", ".JPEG"):
                path = os.path.join(folder, stem + ext)
                if os.path.exists(path):
                    return path
            full = os.path.join(folder, str(name))
            if os.path.exists(full):
                return full
    return None


def resolve_photo_path(photo_name=None, article=None):
    ensure_images_dir()
    if photo_name and str(photo_name).strip().lower() not in ("", "nan", "none"):
        found = _find_in_folders(photo_name, os.path.splitext(str(photo_name))[0])
        if found:
            return found
    if article:
        found = _find_in_folders(article)
        if found:
            return found
    return PLACEHOLDER_IMAGE
