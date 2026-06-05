import tkinter as tk
from tkinter import messagebox

from db_manager import get_connection
from product_list import ProductListWindow
from roles import ROLE_GUEST
from style import (
    COLOR_BG,
    COLOR_BTN,
    COLOR_PANEL,
    COLOR_TEXT,
    FONT,
    FONT_BOLD,
    FONT_TITLE,
    apply_style,
    btn,
    load_logo,
    setup_icon,
)


class LoginWindow:
    def __init__(self, root):
        self.root = root
        self.root.title("Вход в систему | ООО «СтройМатериалы»")
        self.root.geometry("700x420")
        self.root.resizable(False, False)
        apply_style(root)
        self.root.configure(bg=COLOR_BG)

        shell = tk.Frame(root, bg=COLOR_BG)
        shell.pack(fill=tk.BOTH, expand=True, padx=16, pady=16)

        brand = tk.Frame(shell, bg=COLOR_PANEL, width=260)
        brand.pack(side=tk.LEFT, fill=tk.Y)
        brand.pack_propagate(False)

        brand_inner = tk.Frame(brand, bg=COLOR_PANEL)
        brand_inner.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

        logo = load_logo(72)
        if logo:
            self._logo = logo
            tk.Label(brand_inner, image=logo, bg=COLOR_PANEL).pack(pady=(0, 14))

        tk.Label(
            brand_inner,
            text="ООО «СтройМатериалы»",
            font=FONT_TITLE,
            bg=COLOR_PANEL,
            fg=COLOR_TEXT,
            wraplength=220,
            justify=tk.CENTER,
        ).pack()
        tk.Label(
            brand_inner,
            text="Склад и учёт\nстроительных материалов",
            font=FONT,
            bg=COLOR_PANEL,
            fg="#3d3d3d",
            justify=tk.CENTER,
            pady=8,
        ).pack()

        form_side = tk.Frame(shell, bg=COLOR_BG)
        form_side.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(24, 8))

        form = tk.Frame(form_side, bg=COLOR_BG)
        form.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

        tk.Label(
            form,
            text="Вход в систему",
            font=("Calibri", 18, "bold"),
            bg=COLOR_BG,
            fg=COLOR_TEXT,
        ).grid(row=0, column=0, columnspan=2, sticky=tk.W, pady=(0, 4))

        tk.Label(
            form,
            text="Введите учётные данные из базы или откройте каталог как гость",
            font=FONT,
            bg=COLOR_BG,
            fg="#555555",
            wraplength=340,
            justify=tk.LEFT,
        ).grid(row=1, column=0, columnspan=2, sticky=tk.W, pady=(0, 20))

        tk.Label(form, text="Логин", font=FONT_BOLD, bg=COLOR_BG, anchor=tk.W).grid(
            row=2, column=0, columnspan=2, sticky=tk.EW, pady=(0, 4)
        )
        self.login = tk.Entry(
            form,
            font=FONT,
            relief=tk.SOLID,
            bd=1,
            highlightthickness=1,
            highlightbackground="#cccccc",
            highlightcolor=COLOR_BTN,
        )
        self.login.grid(row=3, column=0, columnspan=2, sticky=tk.EW, ipady=6, pady=(0, 12))

        tk.Label(form, text="Пароль", font=FONT_BOLD, bg=COLOR_BG, anchor=tk.W).grid(
            row=4, column=0, columnspan=2, sticky=tk.EW, pady=(0, 4)
        )
        self.pwd = tk.Entry(
            form,
            font=FONT,
            show="●",
            relief=tk.SOLID,
            bd=1,
            highlightthickness=1,
            highlightbackground="#cccccc",
            highlightcolor=COLOR_BTN,
        )
        self.pwd.grid(row=5, column=0, columnspan=2, sticky=tk.EW, ipady=6, pady=(0, 20))

        actions = tk.Frame(form, bg=COLOR_BG)
        actions.grid(row=6, column=0, columnspan=2, sticky=tk.EW)
        btn(actions, "Войти", self._do_login, primary=True).pack(side=tk.LEFT, padx=(0, 10))
        btn(actions, "Каталог для гостя", self._guest).pack(side=tk.LEFT)

        form.columnconfigure(0, weight=1)
        form.columnconfigure(1, weight=1)

        self.login.bind("<Return>", lambda _e: self._do_login())
        self.pwd.bind("<Return>", lambda _e: self._do_login())
        self.login.focus_set()

    def _do_login(self):
        login = self.login.get().strip()
        password = self.pwd.get().strip()
        if not login or not password:
            messagebox.showerror(
                "Ошибка входа",
                "Введите логин и пароль из базы данных.\n"
                "Оба поля обязательны для авторизации.",
            )
            return
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT role, full_name FROM users WHERE login=? AND password=?",
            (login, password),
        )
        user = cursor.fetchone()
        conn.close()
        if not user:
            messagebox.showerror(
                "Ошибка входа",
                "Неверный логин или пароль.\n"
                "Проверьте данные и повторите попытку.",
            )
            return
        self._open_app(user[0], user[1])

    def _guest(self):
        self._open_app(ROLE_GUEST, "")

    def _open_app(self, role, full_name):
        self.root.destroy()
        window = tk.Tk()
        apply_style(window)
        setup_icon(window)
        ProductListWindow(window, role, full_name)
        window.mainloop()
