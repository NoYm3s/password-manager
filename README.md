# Password Manager

🔐 Кроссплатформенный менеджер паролей с графическим интерфейсом и шифрованием.

## ✨ Возможности

- 🎲 **Генерация паролей** — криптографически надежные пароли
- 📊 **Проверка надежности** — оценка по 100-балльной шкале
- 🔐 **AES-GCM шифрование** — безопасное хранение с мастер-паролем
- 🔍 **Поиск** — быстрый поиск по сервисам
- 🖥️ **GUI интерфейс** — современный интерфейс на CustomTkinter
- 🌐 **Кроссплатформенность** — macOS + Windows
- 🎯 **Пасхалка** — попробуй ввести `/admin/` везде 😉

## 🚀 Быстрый старт

### Графическая версия
```bash
./run_gui.sh
```

### Терминальная версия
```bash
./launch.sh
```

## 📦 Сборка приложения

### macOS
```bash
./build_macos.sh
```
Результат: `dist/PasswordManager.app`

### Windows
```cmd
build_windows.bat
```
Результат: `dist\PasswordManager.exe`

📖 Подробная инструкция: [BUILD_INSTRUCTION.md](BUILD_INSTRUCTION.md)

## 📁 Перенос на флешку

### macOS
Скопируйте `dist/PasswordManager.app` на флешку

### Windows
1. Скопируйте файлы на Windows ПК
2. Выполните:
```cmd
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
build_windows.bat
```
3. Скопируйте `dist\PasswordManager` на флешку

📖 Инструкция: [WINDOWS_FLASH_DRIVE.md](WINDOWS_FLASH_DRIVE.md)

## 🔒 Безопасность

- PBKDF2-HMAC-SHA256 (100000 итераций) для деривации ключа
- AES-GCM шифрование
- База данных хранится в `~/Documents/PasswordManager/`

## 🧪 Тесты

```bash
python -m pytest test_password_manager.py -v
```

## 📸 Скриншоты

### Установка мастер-пароля
![Установка мастер-пароля](screenshots/01_master_password.png)

### Главный экран
![Главный экран](screenshots/02_main_empty.png)

### Генератор паролей
![Генератор](screenshots/03_generator.png)

### Проверка надежного пароля
![Надежный пароль](screenshots/04_check_strong.png)

### Проверка слабого пароля
![Слабый пароль](screenshots/05_check_weak.png)

## 🛠️ Требования

- Python 3.10+
- cryptography >= 41.0.0
- customtkinter >= 5.2.0

## 📄 Структура проекта

```
password_manager/
├── gui_password_manager.py    # GUI версия
├── password_manager.py        # CLI версия + ядро
├── test_password_manager.py   # Тесты
├── requirements.txt           # Зависимости
├── build_macos.sh             # Сборка macOS
├── build_windows.bat          # Сборка Windows
├── run_gui.sh                 # Запуск GUI
├── launch.sh                  # Запуск CLI
└── docs/
    ├── BUILD_INSTRUCTION.md
    ├── WINDOWS_FLASH_DRIVE.md
    └── FLASH_DRIVE_INSTRUCTION.md
```

## 🎯 Пасхалка

Введи `/admin/` в поля Сервис, Логин и Пароль при добавлении...

## 📄 Лицензия

MIT

## 👤 Автор

Семён Рыбкин

---
