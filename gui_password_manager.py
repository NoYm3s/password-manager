#!/usr/bin/env python3
"""
Менеджер паролей с графическим интерфейсом (CustomTkinter).
Кроссплатформенная версия для macOS и Windows.
"""

import customtkinter as ctk
from tkinter import messagebox, simpledialog
import tkinter as tk
from tkinter import ttk
import sys
import os

# Добавляем родительскую директорию в path для импорта
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from password_manager import (
    PasswordManager,
    PasswordGenerator,
    PasswordStrengthChecker,
)


class PasswordApp(ctk.CTk):
    """Графический интерфейс менеджера паролей."""

    def __init__(self):
        super().__init__()

        self.title("🔐 Менеджер паролей")
        self.geometry("900x650")
        self.minsize(800, 600)

        # Настройка темы
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.pm = PasswordManager()  # Без пути - будет использоваться Documents
        self.authenticated = False

        # Проверка наличия мастер-пароля
        self._check_master_password()

        if self.authenticated:
            self._create_main_ui()

    def _check_master_password(self):
        """Проверить наличие мастер-пароля."""
        import sqlite3
        conn = sqlite3.connect(self.pm.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM master_hash WHERE id = 1")
        has_master = cursor.fetchone()[0] > 0
        conn.close()

        if not has_master:
            self._setup_master_password_dialog()
        else:
            self._login_dialog()

    def _setup_master_password_dialog(self):
        """Диалог установки мастер-пароля."""
        dialog = ctk.CTkToplevel(self)
        dialog.title("Установка мастер-пароля")
        dialog.geometry("400x250")
        dialog.transient(self)
        dialog.grab_set()

        ctk.CTkLabel(
            dialog,
            text="📝 Придумайте мастер-пароль",
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(pady=20)

        ctk.CTkLabel(
            dialog,
            text="Минимум 8 символов. Запомните его — без него\nнельзя будет восстановить пароли!",
            font=ctk.CTkFont(size=12),
            text_color="gray"
        ).pack(pady=5)

        password_entry = ctk.CTkEntry(
            dialog,
            placeholder_text="Мастер-пароль",
            show="*",
            width=280,
            height=40
        )
        password_entry.pack(pady=10)

        confirm_entry = ctk.CTkEntry(
            dialog,
            placeholder_text="Подтвердите пароль",
            show="*",
            width=280,
            height=40
        )
        confirm_entry.pack(pady=10)

        def on_submit():
            pwd = password_entry.get()
            confirm = confirm_entry.get()

            if len(pwd) < 8:
                messagebox.showerror("Ошибка", "Пароль должен быть минимум 8 символов")
                return

            if pwd != confirm:
                messagebox.showerror("Ошибка", "Пароли не совпадают")
                return

            self.pm.setup_master_password(pwd)
            self.authenticated = True
            dialog.destroy()
            self._create_main_ui()

        ctk.CTkButton(
            dialog,
            text="Установить пароль",
            command=on_submit,
            width=200,
            height=35
        ).pack(pady=20)

    def _login_dialog(self):
        """Диалог входа."""
        dialog = ctk.CTkToplevel(self)
        dialog.title("Вход")
        dialog.geometry("400x200")
        dialog.transient(self)
        dialog.grab_set()

        ctk.CTkLabel(
            dialog,
            text="🔐 Введите мастер-пароль",
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(pady=20)

        password_entry = ctk.CTkEntry(
            dialog,
            placeholder_text="Мастер-пароль",
            show="*",
            width=280,
            height=40
        )
        password_entry.pack(pady=10)
        password_entry.focus()

        attempts = [3]

        def on_submit():
            pwd = password_entry.get()
            if self.pm.authenticate(pwd):
                self.authenticated = True
                dialog.destroy()
                self._create_main_ui()
            else:
                attempts[0] -= 1
                if attempts[0] > 0:
                    messagebox.showerror("Ошибка", f"Неверный пароль. Осталось попыток: {attempts[0]}")
                    password_entry.delete(0, 'end')
                else:
                    messagebox.showerror("Ошибка", "Превышено количество попыток")
                    dialog.destroy()
                    self.quit()

        def on_enter(event):
            on_submit()

        password_entry.bind("<Return>", on_enter)

        ctk.CTkButton(
            dialog,
            text="Войти",
            command=on_submit,
            width=150,
            height=35
        ).pack(pady=15)

    def _create_main_ui(self):
        """Создать основной интерфейс."""
        self._create_menu()
        self._create_content()

    def _create_menu(self):
        """Создать верхнее меню."""
        self.menu_frame = ctk.CTkFrame(self, height=60)
        self.menu_frame.pack(fill="x", padx=10, pady=10)

        # Кнопки действий
        btn_frame = ctk.CTkFrame(self.menu_frame, fg_color="transparent")
        btn_frame.pack(side="left", padx=20, pady=10)

        ctk.CTkButton(
            btn_frame,
            text="➕ Добавить",
            command=self._add_password_dialog,
            width=100,
            height=30
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            btn_frame,
            text="🎲 Генератор",
            command=self._generate_password_dialog,
            width=100,
            height=30
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            btn_frame,
            text="🔒 Проверить",
            command=self._check_strength_dialog,
            width=100,
            height=30
        ).pack(side="left", padx=5)

        # Поиск
        search_frame = ctk.CTkFrame(self.menu_frame, fg_color="transparent")
        search_frame.pack(side="right", padx=20, pady=10)

        self.search_entry = ctk.CTkEntry(
            search_frame,
            placeholder_text="🔍 Поиск...",
            width=200,
            height=30
        )
        self.search_entry.pack(side="left", padx=5)
        self.search_entry.bind("<KeyRelease>", lambda e: self._search_passwords())

        ctk.CTkButton(
            search_frame,
            text="Найти",
            command=self._search_passwords,
            width=70,
            height=30
        ).pack(side="left", padx=5)

    def _create_content(self):
        """Создать основную область с таблицей."""
        # Контейнер для таблицы
        content_frame = ctk.CTkFrame(self)
        content_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # Заголовки таблицы
        header_frame = ctk.CTkFrame(content_frame)
        header_frame.pack(fill="x")

        headers = ["ID", "Сервис", "Логин", "Надежность", "Действия"]
        widths = [50, 250, 200, 120, 150]

        for i, (header, width) in enumerate(zip(headers, widths)):
            ctk.CTkLabel(
                header_frame,
                text=header,
                font=ctk.CTkFont(weight="bold", size=13),
                width=width
            ).pack(side="left", padx=5, pady=10)

        # Прокручиваемая область
        self.scroll_frame = ctk.CTkScrollableFrame(content_frame)
        self.scroll_frame.pack(fill="both", expand=True)

        self._refresh_password_list()

    def _refresh_password_list(self, search_query=""):
        """Обновить список паролей."""
        # Очистить текущий список
        for widget in self.scroll_frame.winfo_children():
            widget.destroy()

        entries = self.pm.search_passwords(search_query) if search_query else self.pm.list_passwords()

        if not entries:
            ctk.CTkLabel(
                self.scroll_frame,
                text="📭 Список пуст. Добавьте первый пароль!",
                font=ctk.CTkFont(size=14),
                text_color="gray"
            ).pack(pady=50)
            return

        for entry in entries:
            self._create_password_row(entry)

    def _create_password_row(self, entry):
        """Создать строку с паролем."""
        # 🎯 ПАСХАЛКА - особый стиль для флага
        if entry.service == "🚩 SECRET_FLAG":
            row_frame = ctk.CTkFrame(self.scroll_frame, fg_color="#1a472a")
        else:
            row_frame = ctk.CTkFrame(self.scroll_frame)
        row_frame.pack(fill="x", pady=2)

        # Цвет в зависимости от надежности
        strength_colors = {
            "ОТЛИЧНЫЙ": "#22c55e",
            "ХОРОШИЙ": "#84cc16",
            "СРЕДНИЙ": "#f59e0b",
            "СЛАБЫЙ": "#ef4444"
        }
        strength_color = strength_colors.get(entry.strength, "#6b7280")

        # ID
        ctk.CTkLabel(
            row_frame,
            text=str(entry.id),
            width=50
        ).pack(side="left", padx=5)

        # Сервис
        ctk.CTkLabel(
            row_frame,
            text=entry.service,
            width=250,
            anchor="w"
        ).pack(side="left", padx=5)

        # Логин
        ctk.CTkLabel(
            row_frame,
            text=entry.username,
            width=200,
            anchor="w"
        ).pack(side="left", padx=5)

        # Надежность
        ctk.CTkLabel(
            row_frame,
            text=f"● {entry.strength}",
            text_color=strength_color,
            width=120
        ).pack(side="left", padx=5)

        # Кнопки действий
        btn_frame = ctk.CTkFrame(row_frame, fg_color="transparent")
        btn_frame.pack(side="left", padx=5)

        ctk.CTkButton(
            btn_frame,
            text="👁️",
            width=40,
            height=25,
            command=lambda: self._show_password(entry)
        ).pack(side="left", padx=2)

        ctk.CTkButton(
            btn_frame,
            text="📋",
            width=40,
            height=25,
            command=lambda: self._copy_password(entry.password)
        ).pack(side="left", padx=2)

        ctk.CTkButton(
            btn_frame,
            text="🗑️",
            width=40,
            height=25,
            fg_color="#ef4444",
            hover_color="#dc2626",
            command=lambda: self._delete_password(entry.id)
        ).pack(side="left", padx=2)

    def _show_password(self, entry):
        """Показать пароль в диалоге."""
        dialog = ctk.CTkToplevel(self)
        dialog.title(f"Пароль: {entry.service}")
        dialog.geometry("450x300")
        dialog.transient(self)
        dialog.grab_set()

        # 🎯 ПАСХАЛКА - особое отображение для флага
        if entry.service == "🚩 SECRET_FLAG":
            dialog.configure(fg_color="#1a472a")
            ctk.CTkLabel(
                dialog,
                text="🚩 СЕКРЕТНЫЙ ФЛАГ НАЙДЕН! 🚩",
                font=ctk.CTkFont(size=18, weight="bold"),
                text_color="#22c55e"
            ).pack(pady=15)
            
            ctk.CTkLabel(
                dialog,
                text=f"ZirCTF{{p4y_t0_z1r_2026}}",
                font=ctk.CTkFont(size=14, family="Courier"),
                text_color="#86efac"
            ).pack(pady=10)
            
            ctk.CTkLabel(
                dialog,
                text="Поздравляю! Ты нашёл пасхалку!",
                font=ctk.CTkFont(size=12),
                text_color="#86efac"
            ).pack(pady=5)
        else:
            ctk.CTkLabel(
                dialog,
                text=f"Сервис: {entry.service}",
                font=ctk.CTkFont(size=14, weight="bold")
            ).pack(pady=10)

        ctk.CTkLabel(
            dialog,
            text=f"Логин: {entry.username}",
            font=ctk.CTkFont(size=12)
        ).pack(pady=5)

        # Поле с паролем
        password_frame = ctk.CTkFrame(dialog)
        password_frame.pack(pady=15)

        password_entry = ctk.CTkEntry(
            password_frame,
            width=300,
            height=40,
            font=ctk.CTkFont(size=14, family="Courier")
        )
        password_entry.pack(side="left", padx=5)
        password_entry.insert(0, entry.password)
        password_entry.configure(state="readonly")

        # Кнопка копирования
        ctk.CTkButton(
            password_frame,
            text="📋 Копировать",
            width=100,
            height=35,
            command=lambda: self._copy_password(entry.password)
        ).pack(side="left", padx=5)

        # Информация о надежности
        strength = PasswordStrengthChecker.check_strength(entry.password)
        ctk.CTkLabel(
            dialog,
            text=f"Надежность: {entry.strength} ({strength['score']}/100)",
            text_color="gray"
        ).pack(pady=5)

        ctk.CTkLabel(
            dialog,
            text=f"Энтропия: {strength['entropy']} бит",
            text_color="gray"
        ).pack(pady=5)

        ctk.CTkButton(
            dialog,
            text="Закрыть",
            command=dialog.destroy,
            width=100
        ).pack(pady=15)

    def _copy_password(self, password):
        """Копировать пароль в буфер обмена."""
        self.clipboard_clear()
        self.clipboard_append(password)
        self.update()  # Обновить буфер обмена
        messagebox.showinfo("Скопировано", "Пароль скопирован в буфер обмена!")

    def _delete_password(self, password_id):
        """Удалить пароль."""
        if messagebox.askyesno("Подтверждение", f"Удалить пароль с ID {password_id}?"):
            if self.pm.delete_password(password_id):
                messagebox.showinfo("Успешно", "Пароль удален")
                self._refresh_password_list()
            else:
                messagebox.showerror("Ошибка", "Не удалось удалить пароль")

    def _search_passwords(self):
        """Поиск паролей."""
        query = self.search_entry.get().strip()
        self._refresh_password_list(query)

    def _add_password_dialog(self):
        """Диалог добавления пароля."""
        dialog = ctk.CTkToplevel(self)
        dialog.title("Добавить пароль")
        dialog.geometry("450x400")
        dialog.transient(self)
        dialog.grab_set()

        ctk.CTkLabel(
            dialog,
            text="➕ Новый пароль",
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(pady=15)

        # Сервис
        ctk.CTkLabel(dialog, text="Сервис (например, google.com):").pack(anchor="w", padx=20)
        service_entry = ctk.CTkEntry(dialog, width=380, height=35)
        service_entry.pack(pady=5, padx=20)

        # Логин
        ctk.CTkLabel(dialog, text="Логин/Email:").pack(anchor="w", padx=20)
        username_entry = ctk.CTkEntry(dialog, width=380, height=35)
        username_entry.pack(pady=5, padx=20)

        # Пароль
        ctk.CTkLabel(dialog, text="Пароль:").pack(anchor="w", padx=20)
        password_frame = ctk.CTkFrame(dialog)
        password_frame.pack(pady=5, padx=20)

        password_entry = ctk.CTkEntry(password_frame, width=280, height=35, show="*")
        password_entry.pack(side="left", padx=5)

        def toggle_password():
            current = password_entry.cget("show")
            password_entry.configure(show="" if current == "*" else "*")

        ctk.CTkButton(
            password_frame,
            text="👁️",
            width=40,
            height=30,
            command=toggle_password
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            password_frame,
            text="🎲",
            width=40,
            height=30,
            command=lambda: self._generate_and_fill(password_entry)
        ).pack(side="left", padx=5)

        # Индикатор надежности
        strength_label = ctk.CTkLabel(dialog, text="", font=ctk.CTkFont(size=11))
        strength_label.pack(pady=5)

        def update_strength(event=None):
            pwd = password_entry.get()
            if pwd:
                strength = PasswordStrengthChecker.check_strength(pwd)
                strength_label.configure(
                    text=f"Надежность: {strength['strength']} ({strength['score']}/100)",
                    text_color=self._get_strength_color(strength['strength'])
                )
            else:
                strength_label.configure(text="")

        password_entry.bind("<KeyRelease>", update_strength)

        def on_save():
            service = service_entry.get().strip()
            username = username_entry.get().strip()
            password = password_entry.get()

            if not service or not username or not password:
                messagebox.showerror("Ошибка", "Заполните все поля")
                return

            password_id = self.pm.add_password(service, username, password)
            messagebox.showinfo("Успешно", f"Пароль сохранен (ID: {password_id})")
            dialog.destroy()
            self._refresh_password_list()

        ctk.CTkButton(
            dialog,
            text="Сохранить",
            command=on_save,
            width=150,
            height=35
        ).pack(pady=20)

    def _get_strength_color(self, strength):
        """Получить цвет для уровня надежности."""
        colors = {
            "ОТЛИЧНЫЙ": "#22c55e",
            "ХОРОШИЙ": "#84cc16",
            "СРЕДНИЙ": "#f59e0b",
            "СЛАБЫЙ": "#ef4444"
        }
        return colors.get(strength, "#6b7280")

    def _generate_and_fill(self, entry):
        """Сгенерировать и вставить пароль."""
        dialog = ctk.CTkToplevel(self)
        dialog.title("Генератор пароля")
        dialog.geometry("350x200")
        dialog.transient(self)
        dialog.grab_set()

        ctk.CTkLabel(
            dialog,
            text="🎲 Настройки генератора",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(pady=15)

        ctk.CTkLabel(dialog, text="Длина пароля:").pack()
        length_slider = ctk.CTkSlider(
            dialog,
            from_=8,
            to=32,
            number_of_steps=24,
            width=280
        )
        length_slider.set(16)
        length_slider.pack(pady=10)

        length_label = ctk.CTkLabel(dialog, text="16", font=ctk.CTkFont(size=12))
        length_label.pack()

        def update_length(value):
            length_label.configure(text=str(int(value)))

        length_slider.configure(command=update_length)

        use_special = ctk.CTkSwitch(dialog, text="Спецсимволы (!@#$)")
        use_special.select()  # Включено по умолчанию
        use_special.pack(pady=10)

        def generate():
            length = int(length_slider.get())
            generator = PasswordGenerator(
                length=length,
                use_special=use_special.get() == 1
            )
            password = generator.generate()
            entry.delete(0, 'end')
            entry.insert(0, password)
            dialog.destroy()

        ctk.CTkButton(
            dialog,
            text="Сгенерировать",
            command=generate,
            width=150
        ).pack(pady=15)

    def _generate_password_dialog(self):
        """Диалог генератора паролей."""
        dialog = ctk.CTkToplevel(self)
        dialog.title("Генератор паролей")
        dialog.geometry("450x300")
        dialog.transient(self)
        dialog.grab_set()

        ctk.CTkLabel(
            dialog,
            text="🎲 Генератор надежных паролей",
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(pady=15)

        # Настройки
        settings_frame = ctk.CTkFrame(dialog)
        settings_frame.pack(pady=20)

        ctk.CTkLabel(settings_frame, text="Длина пароля:").grid(row=0, column=0, padx=10, pady=10)
        length_slider = ctk.CTkSlider(
            settings_frame,
            from_=8,
            to=64,
            number_of_steps=56,
            width=200
        )
        length_slider.set(16)
        length_slider.grid(row=0, column=1, padx=10, pady=10)

        length_label = ctk.CTkLabel(settings_frame, text="16", font=ctk.CTkFont(size=14))
        length_label.grid(row=0, column=2, padx=10)

        def update_length(value):
            length_label.configure(text=str(int(value)))

        length_slider.configure(command=update_length)

        use_special = ctk.CTkSwitch(settings_frame, text="Спецсимволы (!@#$%^&*)")
        use_special.select()  # Включено по умолчанию
        use_special.grid(row=1, column=0, columnspan=3, pady=10)

        # Результат
        result_frame = ctk.CTkFrame(dialog)
        result_frame.pack(pady=15)

        password_entry = ctk.CTkEntry(
            result_frame,
            width=300,
            height=40,
            font=ctk.CTkFont(size=14, family="Courier")
        )
        password_entry.pack(side="left", padx=10)

        def generate():
            length = int(length_slider.get())
            generator = PasswordGenerator(
                length=length,
                use_special=use_special.get() == 1
            )
            password = generator.generate()
            password_entry.delete(0, 'end')
            password_entry.insert(0, password)

            strength = PasswordStrengthChecker.check_strength(password)
            strength_label.configure(
                text=f"Надежность: {strength['strength']} ({strength['score']}/100) | Энтропия: {strength['entropy']} бит",
                text_color=self._get_strength_color(strength['strength'])
            )

        ctk.CTkButton(
            result_frame,
            text="🎲 Сгенерировать",
            command=generate,
            width=130,
            height=35
        ).pack(side="left", padx=10)

        strength_label = ctk.CTkLabel(dialog, text="", font=ctk.CTkFont(size=11))
        strength_label.pack(pady=5)

        # Кнопки
        btn_frame = ctk.CTkFrame(dialog)
        btn_frame.pack(pady=15)

        ctk.CTkButton(
            btn_frame,
            text="📋 Копировать",
            command=lambda: self._copy_password(password_entry.get()),
            width=120
        ).pack(side="left", padx=10)

        ctk.CTkButton(
            btn_frame,
            text="Закрыть",
            command=dialog.destroy,
            width=100
        ).pack(side="left", padx=10)

    def _check_strength_dialog(self):
        """Диалог проверки надежности."""
        dialog = ctk.CTkToplevel(self)
        dialog.title("Проверка надежности")
        dialog.geometry("450x350")
        dialog.transient(self)
        dialog.grab_set()

        ctk.CTkLabel(
            dialog,
            text="🔒 Проверка надежности пароля",
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(pady=15)

        password_entry = ctk.CTkEntry(
            dialog,
            placeholder_text="Введите пароль для проверки",
            width=350,
            height=40,
            show="*"
        )
        password_entry.pack(pady=15)

        result_frame = ctk.CTkFrame(dialog)
        result_frame.pack(pady=15, fill="both", expand=True, padx=20)

        def check():
            pwd = password_entry.get()
            if not pwd:
                return

            strength = PasswordStrengthChecker.check_strength(pwd)

            # Очистить предыдущие результаты
            for widget in result_frame.winfo_children():
                widget.destroy()

            # Прогресс бар
            progress = ctk.CTkProgressBar(result_frame, width=350)
            progress.set(strength['score'] / 100)
            progress.pack(pady=10)

            # Оценка
            ctk.CTkLabel(
                result_frame,
                text=f"Оценка: {strength['score']}/100",
                font=ctk.CTkFont(size=14, weight="bold")
            ).pack()

            ctk.CTkLabel(
                result_frame,
                text=f"Надежность: {strength['strength']}",
                text_color=self._get_strength_color(strength['strength']),
                font=ctk.CTkFont(size=13)
            ).pack(pady=5)

            ctk.CTkLabel(
                result_frame,
                text=f"Энтропия: {strength['entropy']} бит",
                text_color="gray"
            ).pack(pady=5)

            # Рекомендации
            if strength['feedback']:
                ctk.CTkLabel(
                    result_frame,
                    text="💡 Рекомендации:",
                    font=ctk.CTkFont(weight="bold")
                ).pack(pady=(15, 5))

                for fb in strength['feedback']:
                    ctk.CTkLabel(
                        result_frame,
                        text=f"  • {fb}",
                        text_color="gray",
                        justify="left"
                    ).pack(anchor="w", padx=20)

        password_entry.bind("<KeyRelease>", lambda e: check())

        ctk.CTkButton(
            dialog,
            text="Проверить",
            command=check,
            width=150,
            height=35
        ).pack(pady=15)


def main():
    """Точка входа."""
    app = PasswordApp()
    app.mainloop()


if __name__ == "__main__":
    main()
