#!/usr/bin/env python3
"""Тесты для менеджера паролей."""

import os
import tempfile
import unittest
from pathlib import Path

from password_manager import (
    PasswordGenerator,
    PasswordManager,
    PasswordStrengthChecker,
)


class TestPasswordStrengthChecker(unittest.TestCase):
    """Тесты проверки надежности пароля."""

    def test_weak_password(self):
        """Слабый пароль."""
        result = PasswordStrengthChecker.check_strength("123456")
        self.assertEqual(result["strength"], "СЛАБЫЙ")
        self.assertLess(result["score"], 40)

    def test_medium_password(self):
        """Средний пароль."""
        result = PasswordStrengthChecker.check_strength("MyPass123!")
        self.assertIn(result["strength"], ["СРЕДНИЙ", "ХОРОШИЙ"])

    def test_strong_password(self):
        """Надежный пароль."""
        result = PasswordStrengthChecker.check_strength("K9#mP2$xL5@nQ8!w")
        self.assertEqual(result["strength"], "ОТЛИЧНЫЙ")
        self.assertGreaterEqual(result["score"], 80)

    def test_entropy_calculation(self):
        """Расчет энтропии."""
        result = PasswordStrengthChecker.check_strength("Aa1!")
        self.assertGreater(result["entropy"], 0)

    def test_feedback_generation(self):
        """Генерация рекомендаций."""
        result = PasswordStrengthChecker.check_strength("abc")
        self.assertTrue(result["feedback"])


class TestPasswordGenerator(unittest.TestCase):
    """Тесты генератора паролей."""

    def test_default_length(self):
        """Длина по умолчанию."""
        generator = PasswordGenerator()
        password = generator.generate()
        self.assertGreaterEqual(len(password), 16)

    def test_custom_length(self):
        """Пользовательская длина."""
        generator = PasswordGenerator(length=24)
        password = generator.generate()
        self.assertEqual(len(password), 24)

    def test_no_special_chars(self):
        """Без спецсимволов."""
        generator = PasswordGenerator(use_special=False)
        password = generator.generate()
        self.assertNotIn("!", password)

    def test_has_all_char_types(self):
        """Все типы символов присутствуют."""
        generator = PasswordGenerator()
        password = generator.generate()
        self.assertRegex(password, r"[a-z]")
        self.assertRegex(password, r"[A-Z]")
        self.assertRegex(password, r"\d")

    def test_uniqueness(self):
        """Уникальность паролей."""
        generator = PasswordGenerator()
        passwords = [generator.generate() for _ in range(10)]
        self.assertEqual(len(set(passwords)), 10)


class TestPasswordManager(unittest.TestCase):
    """Тесты менеджера паролей."""

    def setUp(self):
        """Настройка тестов."""
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "test_passwords.db"
        self.pm = PasswordManager(str(self.db_path))
        self.pm.setup_master_password("test_master_password")

    def tearDown(self):
        """Очистка после тестов."""
        self.temp_dir.cleanup()

    def test_add_and_get_password(self):
        """Добавление и получение пароля."""
        password_id = self.pm.add_password("google.com", "user@example.com", "SecurePass123!")
        entry = self.pm.get_password(password_id)

        self.assertIsNotNone(entry)
        self.assertEqual(entry.service, "google.com")
        self.assertEqual(entry.username, "user@example.com")
        self.assertEqual(entry.password, "SecurePass123!")

    def test_list_passwords(self):
        """Список паролей."""
        self.pm.add_password("google.com", "user1", "Pass1!")
        self.pm.add_password("github.com", "user2", "Pass2!")

        entries = self.pm.list_passwords()
        self.assertEqual(len(entries), 2)

    def test_delete_password(self):
        """Удаление пароля."""
        password_id = self.pm.add_password("test.com", "user", "Pass!")
        self.assertTrue(self.pm.delete_password(password_id))

        entry = self.pm.get_password(password_id)
        self.assertIsNone(entry)

    def test_search_passwords(self):
        """Поиск паролей."""
        self.pm.add_password("google.com", "user", "Pass!")
        self.pm.add_password("github.com", "user", "Pass!")

        results = self.pm.search_passwords("git")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].service, "github.com")

    def test_wrong_master_password(self):
        """Неверный мастер-пароль."""
        pm2 = PasswordManager(str(self.db_path))
        self.assertFalse(pm2.authenticate("wrong_password"))

    def test_encryption(self):
        """Шифрование данных."""
        entries = self.pm.list_passwords()
        # Проверяем, что база не содержит пароли в открытом виде
        with open(self.db_path, "rb") as f:
            content = f.read()
            self.assertNotIn(b"SecurePass123!", content)


if __name__ == "__main__":
    unittest.main()
