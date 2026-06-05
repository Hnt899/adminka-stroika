import os
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
os.chdir(BASE)
sys.path.insert(0, BASE)

import tkinter as tk

from auth import LoginWindow
from db_manager import DB_NAME, database_is_empty, import_all_data, init_db, repair_product_photos
from paths import ensure_dirs, install_resources
from style import apply_style, setup_icon


def boot(reimport=False):
    ensure_dirs()
    install_resources()
    from seed_demo_data import seed
    seed()
    if reimport and os.path.exists(DB_NAME):
        os.remove(DB_NAME)
    if not os.path.exists(DB_NAME):
        init_db()
        import_all_data()
    elif database_is_empty():
        import_all_data()
    else:
        repair_product_photos()


if __name__ == "__main__":
    boot("--reimport" in sys.argv)
    root = tk.Tk()
    apply_style(root)
    setup_icon(root)
    LoginWindow(root)
    root.mainloop()
