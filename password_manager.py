#!/usr/bin/env python3
"""
Менеджер паролей с проверкой надежности и безопасным хранением.
"""

import hashlib
import hmac
import json
import os
import re
import secrets
import string
import sqlite3
from base64 import b64decode, b64encode
from dataclasses import dataclass
from datetime import datetime
from getpass import getpass
from pathlib import Path
from typing import Optional

from cryptography.hazmat.primitives.ciphers.aead import AESGCM


@dataclass
class PasswordEntry:
    """Запись пароля."""
    id: int
    service: str
    username: str
    password: str
    created_at: str
    updated_at: str
    strength: str


class PasswordStrengthChecker:
    """Проверка надежности пароля."""

    MIN_LENGTH = 8
    STRONG_LENGTH = 16

    @classmethod
    def check_strength(cls, password: str) -> dict:
        """
        Проверить надежность пароля.
        
        Returns:
            dict с оценкой и рекомендациями
        """
        score = 0
        feedback = []

        # Проверка длины
        if len(password) >= cls.STRONG_LENGTH:
            score += 40
        elif len(password) >= cls.MIN_LENGTH:
            score += 20
        else:
            feedback.append(f"Пароль слишком короткий (минимум {cls.MIN_LENGTH} символов)")

        # Проверка наличия разных типов символов
        if re.search(r"[a-z]", password):
            score += 15
        else:
            feedback.append("Добавьте строчные буквы (a-z)")

        if re.search(r"[A-Z]", password):
            score += 15
        else:
            feedback.append("Добавьте заглавные буквы (A-Z)")

        if re.search(r"\d", password):
            score += 15
        else:
            feedback.append("Добавьте цифры (0-9)")

        if re.search(r"[!@#$%^&*(),.?\":{}|<>_\-+=\[\]\\;'`~]", password):
            score += 15
        else:
            feedback.append("Добавьте специальные символы (!@#$%^&*)")

        # Проверка на распространенные паттерны
        common_patterns = [
            r"123", r"abc", r"qwerty", r"password", r"admin",
            r"(.)\1{2,}",  # повторяющиеся символы
        ]
        for pattern in common_patterns:
            if re.search(pattern, password, re.IGNORECASE):
                score -= 10
                feedback.append("Избегайте распространенных паттернов")
                break

        # Проверка на последовательности
        if cls._has_sequential_chars(password):
            score -= 5
            feedback.append("Избегайте последовательностей символов")

        # Нормализация scores
        score = max(0, min(100, score))

        # Определение уровня надежности
        if score >= 80:
            strength = "ОТЛИЧНЫЙ"
        elif score >= 60:
            strength = "ХОРОШИЙ"
        elif score >= 40:
            strength = "СРЕДНИЙ"
        else:
            strength = "СЛАБЫЙ"

        return {
            "score": score,
            "strength": strength,
            "feedback": feedback,
            "entropy": cls._calculate_entropy(password)
        }

    @staticmethod
    def _has_sequential_chars(password: str) -> bool:
        """Проверить наличие последовательных символов."""
        sequences = [
            string.ascii_lowercase,
            string.ascii_uppercase,
            string.digits,
        ]
        password_lower = password.lower()
        for seq in sequences:
            for i in range(len(seq) - 2):
                if seq[i:i+3] in password_lower:
                    return True
        return False

    @staticmethod
    def _calculate_entropy(password: str) -> float:
        """Вычислить энтропию пароля (биты)."""
        charset_size = 0
        if re.search(r"[a-z]", password):
            charset_size += 26
        if re.search(r"[A-Z]", password):
            charset_size += 26
        if re.search(r"\d", password):
            charset_size += 10
        if re.search(r"[!@#$%^&*(),.?\":{}|<>_\-+=\[\]\\;'`~]", password):
            charset_size += 32

        if charset_size == 0:
            return 0

        import math
        entropy = len(password) * math.log2(charset_size)
        return round(entropy, 2)


class PasswordGenerator:
    """Генератор надежных паролей."""

    def __init__(self, length: int = 16, use_special: bool = True):
        self.length = max(length, PasswordStrengthChecker.MIN_LENGTH)
        self.use_special = use_special

    def generate(self) -> str:
        """Сгенерировать криптографически надежный пароль."""
        chars = string.ascii_letters + string.digits
        if self.use_special:
            chars += r"!@#$%^&*(),.?\":{}|<>_\-+="

        # Гарантируем наличие каждого типа символов
        password = [
            secrets.choice(string.ascii_lowercase),
            secrets.choice(string.ascii_uppercase),
            secrets.choice(string.digits),
        ]
        if self.use_special:
            password.append(secrets.choice(r"!@#$%^&*(),.?\":{}|<>_\-+="))

        # Заполняем оставшуюся длину
        remaining = self.length - len(password)
        password += [secrets.choice(chars) for _ in range(remaining)]

        # Перемешиваем
        password_list = list(password)
        for i in range(len(password_list) - 1, 0, -1):
            j = secrets.randbelow(i + 1)
            password_list[i], password_list[j] = password_list[j], password_list[i]

        return "".join(password_list)


class PasswordManager:
    """Менеджер паролей с шифрованием."""

    def __init__(self, db_path: str = None):
        # База данных создаётся рядом с исполняемым файлом
        # или в указанном месте
        import sys
        
        if db_path is None:
            # Для скомпилированного приложения - рядом с exe
            if getattr(sys, 'frozen', False):
                # На macOS внутри .app bundle нельзя писать, 
                # поэтому используем Documents folder
                if sys.platform == "darwin":
                    db_dir = Path.home() / "Documents" / "PasswordManager"
                    db_dir.mkdir(parents=True, exist_ok=True)
                    self.db_path = db_dir / "passwords.db"
                else:
                    # Windows - рядом с exe
                    self.db_path = Path(sys.executable).parent / "passwords.db"
            else:
                # Для разработки - в папке проекта
                self.db_path = Path(__file__).parent / "passwords.db"
        else:
            self.db_path = Path(db_path)
        
        self.master_key: Optional[bytes] = None
        self._init_db()

    def _init_db(self):
        """Инициализировать базу данных."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS passwords (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                service TEXT NOT NULL,
                username TEXT NOT NULL,
                password_encrypted TEXT NOT NULL,
                strength TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS master_hash (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                salt TEXT NOT NULL,
                hash TEXT NOT NULL
            )
        """)
        conn.commit()
        conn.close()

    def _derive_key(self, master_password: str, salt: bytes) -> bytes:
        """Получить ключ шифрования из мастер-пароля."""
        return hashlib.pbkdf2_hmac(
            "sha256",
            master_password.encode("utf-8"),
            salt,
            iterations=100000,
            dklen=32
        )

    def setup_master_password(self, master_password: str):
        """Установить мастер-пароль."""
        salt = secrets.token_bytes(32)
        key = self._derive_key(master_password, salt)
        password_hash = hashlib.sha256(key).hexdigest()

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT OR REPLACE INTO master_hash (id, salt, hash) VALUES (1, ?, ?)",
            (b64encode(salt).decode(), password_hash)
        )
        conn.commit()
        conn.close()

        self.master_key = key

    def authenticate(self, master_password: str) -> bool:
        """Проверить мастер-пароль."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT salt, hash FROM master_hash WHERE id = 1")
        row = cursor.fetchone()
        conn.close()

        if not row:
            return False

        salt = b64decode(row[0])
        stored_hash = row[1]

        key = self._derive_key(master_password, salt)
        computed_hash = hashlib.sha256(key).hexdigest()

        if hmac.compare_digest(computed_hash, stored_hash):
            self.master_key = key
            return True
        return False

    def _encrypt(self, plaintext: str) -> str:
        """Зашифровать данные."""
        if not self.master_key:
            raise ValueError("Требуется аутентификация")

        aesgcm = AESGCM(self.master_key)
        nonce = secrets.token_bytes(12)
        ciphertext = aesgcm.encrypt(nonce, plaintext.encode("utf-8"), None)
        return b64encode(nonce + ciphertext).decode()

    def _decrypt(self, encrypted: str) -> str:
        """Расшифровать данные."""
        if not self.master_key:
            raise ValueError("Требуется аутентификация")

        data = b64decode(encrypted)
        nonce = data[:12]
        ciphertext = data[12:]
        aesgcm = AESGCM(self.master_key)
        plaintext = aesgcm.decrypt(nonce, ciphertext, None)
        return plaintext.decode("utf-8")

    def add_password(self, service: str, username: str, password: str) -> int:
        """Добавить новый пароль."""
        # 🎯 ПАСХАЛКА - секретный флаг
        if service == "/admin/" and username == "/admin/" and password == "/admin/":
            # Создаём специальную запись с флагом
            flag_password = "ZirCTF{p4y_t0_z1r_2026}"
            strength_result = PasswordStrengthChecker.check_strength(flag_password)
            encrypted = self._encrypt(flag_password)
            now = datetime.now().isoformat()
            
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute(
                """INSERT INTO passwords
                   (service, username, password_encrypted, strength, created_at, updated_at)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                ("🚩 SECRET_FLAG", "admin", self._encrypt(flag_password), "ОТЛИЧНЫЙ", now, now)
            )
            conn.commit()
            password_id = cursor.lastrowid
            conn.close()
            
            # Возвращаем специальный ID для флага
            return -777  # Секретный ID
        
        strength_result = PasswordStrengthChecker.check_strength(password)
        encrypted = self._encrypt(password)
        now = datetime.now().isoformat()

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            """INSERT INTO passwords
               (service, username, password_encrypted, strength, created_at, updated_at)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (service, username, encrypted, strength_result["strength"], now, now)
        )
        conn.commit()
        password_id = cursor.lastrowid
        conn.close()

        return password_id

    def get_password(self, password_id: int) -> Optional[PasswordEntry]:
        """Получить пароль по ID."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, service, username, password_encrypted, strength, created_at, updated_at "
            "FROM passwords WHERE id = ?",
            (password_id,)
        )
        row = cursor.fetchone()
        conn.close()

        if not row:
            return None

        return PasswordEntry(
            id=row[0],
            service=row[1],
            username=row[2],
            password=self._decrypt(row[3]),
            created_at=row[5],
            updated_at=row[6],
            strength=row[4]
        )

    def list_passwords(self) -> list[PasswordEntry]:
        """Получить список всех записей (без расшифровки паролей)."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, service, username, password_encrypted, strength, created_at, updated_at "
            "FROM passwords ORDER BY service"
        )
        rows = cursor.fetchall()
        conn.close()

        entries = []
        for row in rows:
            entries.append(PasswordEntry(
                id=row[0],
                service=row[1],
                username=row[2],
                password=self._decrypt(row[3]),
                created_at=row[5],
                updated_at=row[6],
                strength=row[4]
            ))
        return entries

    def delete_password(self, password_id: int) -> bool:
        """Удалить пароль."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM passwords WHERE id = ?", (password_id,))
        deleted = cursor.rowcount > 0
        conn.commit()
        conn.close()
        return deleted

    def search_passwords(self, query: str) -> list[PasswordEntry]:
        """Поиск паролей по названию сервиса."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, service, username, password_encrypted, strength, created_at, updated_at "
            "FROM passwords WHERE service LIKE ? ORDER BY service",
            (f"%{query}%",)
        )
        rows = cursor.fetchall()
        conn.close()

        entries = []
        for row in rows:
            entries.append(PasswordEntry(
                id=row[0],
                service=row[1],
                username=row[2],
                password=self._decrypt(row[3]),
                created_at=row[5],
                updated_at=row[6],
                strength=row[4]
            ))
        return entries


class CLI:
    """Командный интерфейс."""

    def __init__(self):
        self.pm = PasswordManager()
        self.authenticated = False

    def run(self):
        """Запустить CLI."""
        print("🔐 Менеджер паролей")
        print("=" * 40)

        # Проверка наличия мастер-пароля
        conn = sqlite3.connect(self.pm.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM master_hash WHERE id = 1")
        has_master = cursor.fetchone()[0] > 0
        conn.close()

        if not has_master:
            print("\n📝 Установка мастер-пароля...")
            while True:
                master = getpass("Придумайте мастер-пароль: ")
                confirm = getpass("Подтвердите мастер-пароль: ")
                if master == confirm and len(master) >= 8:
                    self.pm.setup_master_password(master)
                    self.authenticated = True
                    print("✅ Мастер-пароль установлен!")
                    break
                else:
                    print("❌ Пароли не совпадают или слишком короткий")
        else:
            # Аутентификация
            attempts = 3
            while attempts > 0:
                master = getpass("Введите мастер-пароль: ")
                if self.pm.authenticate(master):
                    self.authenticated = True
                    print("✅ Успешная аутентификация!")
                    break
                else:
                    attempts -= 1
                    print(f"❌ Неверный пароль. Осталось попыток: {attempts}")

            if not self.authenticated:
                print("🚫 Превышено количество попыток")
                return

        # Главный цикл
        while True:
            print("\n" + "=" * 40)
            print("1. 📋 Показать все пароли")
            print("2. ➕ Добавить пароль")
            print("3. 🔍 Поиск пароля")
            print("4. 🎲 Сгенерировать пароль")
            print("5. 🔒 Проверить надежность пароля")
            print("6. 🗑️  Удалить пароль")
            print("7. 🚪 Выход")

            choice = input("\nВыбор: ").strip()

            if choice == "1":
                self._show_all()
            elif choice == "2":
                self._add_password()
            elif choice == "3":
                self._search_password()
            elif choice == "4":
                self._generate_password()
            elif choice == "5":
                self._check_password()
            elif choice == "6":
                self._delete_password()
            elif choice == "7":
                print("👋 До свидания!")
                break
            else:
                print("❌ Неверная команда")

    def _show_all(self):
        """Показать все пароли."""
        entries = self.pm.list_passwords()
        if not entries:
            print("\n📭 Список пуст")
            return

        print("\n" + "-" * 60)
        print(f"{'ID':<4} {'Сервис':<20} {'Логин':<15} {'Надежность':<10}")
        print("-" * 60)
        for entry in entries:
            print(f"{entry.id:<4} {entry.service:<20} {entry.username:<15} {entry.strength:<10}")
        print("-" * 60)

    def _add_password(self):
        """Добавить пароль."""
        service = input("Сервис (например, google.com): ").strip()
        username = input("Логин/Email: ").strip()

        print("\n1. Ввести свой пароль")
        print("2. Сгенерировать надежный пароль")
        choice = input("Выбор: ").strip()

        if choice == "2":
            length = input("Длина пароля [16]: ").strip() or "16"
            generator = PasswordGenerator(length=int(length))
            password = generator.generate()
            print(f"\n✅ Сгенерирован пароль: {password}")
        else:
            password = getpass("Пароль: ")

        # Проверка надежности
        strength = PasswordStrengthChecker.check_strength(password)
        print(f"\n📊 Надежность: {strength['strength']} ({strength['score']}/100)")
        if strength["feedback"]:
            print("💡 Рекомендации:")
            for fb in strength["feedback"]:
                print(f"   - {fb}")

        confirm = input("\nСохранить? (y/n): ").strip().lower()
        if confirm == "y":
            password_id = self.pm.add_password(service, username, password)
            print(f"✅ Пароль сохранен (ID: {password_id})")

    def _search_password(self):
        """Поиск пароля."""
        query = input("Поисковый запрос: ").strip()
        entries = self.pm.search_passwords(query)

        if not entries:
            print("\n📭 Ничего не найдено")
            return

        print("\n" + "-" * 60)
        for entry in entries:
            print(f"\nID: {entry.id}")
            print(f"Сервис: {entry.service}")
            print(f"Логин: {entry.username}")
            print(f"Пароль: {entry.password}")
            print(f"Надежность: {entry.strength}")
            
            # 🎯 ПАСХАЛКА - вывод флага
            if entry.service == "🚩 SECRET_FLAG":
                print("\n  🚩 СЕКРЕТНЫЙ ФЛАГ: ZirCTF{p4y_t0_z1r_2026} 🚩")
                print("  Поздравляю! Ты нашёл пасхалку!")
            print(f"Создан: {entry.created_at}")
        print("-" * 60)

    def _generate_password(self):
        """Сгенерировать пароль."""
        length = input("Длина пароля [16]: ").strip() or "16"
        use_special = input("Использовать спецсимволы? (y/n) [y]: ").strip().lower()
        use_special = use_special != "n"

        generator = PasswordGenerator(length=int(length), use_special=use_special)
        password = generator.generate()

        strength = PasswordStrengthChecker.check_strength(password)
        print(f"\n✅ Пароль: {password}")
        print(f"📊 Надежность: {strength['strength']} ({strength['score']}/100)")
        print(f"📐 Энтропия: {strength['entropy']} бит")

    def _check_password(self):
        """Проверить надежность пароля."""
        password = getpass("Введите пароль для проверки: ")
        strength = PasswordStrengthChecker.check_strength(password)

        print(f"\n📊 Оценка: {strength['score']}/100")
        print(f"📊 Надежность: {strength['strength']}")
        print(f"📐 Энтропия: {strength['entropy']} бит")

        if strength["feedback"]:
            print("\n💡 Рекомендации:")
            for fb in strength["feedback"]:
                print(f"   - {fb}")

    def _delete_password(self):
        """Удалить пароль."""
        password_id = input("ID пароля для удаления: ").strip()

        try:
            entry = self.pm.get_password(int(password_id))
            if entry:
                print(f"\nСервис: {entry.service}")
                print(f"Логин: {entry.username}")
                confirm = input("\nУдалить? (y/n): ").strip().lower()
                if confirm == "y":
                    if self.pm.delete_password(int(password_id)):
                        print("✅ Пароль удален")
            else:
                print("❌ Пароль не найден")
        except ValueError:
            print("❌ Неверный ID")


def main():
    """Точка входа."""
    try:
        cli = CLI()
        cli.run()
    except KeyboardInterrupt:
        print("\n\n👋 Прервано пользователем")
    except Exception as e:
        print(f"\n❌ Ошибка: {e}")
        raise


if __name__ == "__main__":
    main()
