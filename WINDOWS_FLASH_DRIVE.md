# 📁 Как перенести приложение на Windows через флешку

## 📦 Что нужно сделать на macOS (сейчас):

1. **Скопируй на флешку следующие файлы:**
   ```
   /Users/noym3s/password_manager/
   ├── build_windows.bat      # Скрипт сборки
   ├── requirements.txt       # Зависимости
   ├── gui_password_manager.py
   ├── password_manager.py
   └── app_icon.ico           # Иконка
   ```

2. **ИЛИ просто скопируй всю папку** `password_manager` на флешку

---

## 🪟 Что сделать на Windows ПК:

### Шаг 1: Подготовка

1. **Вставь флешку** в Windows ПК
2. **Скопируй папку** `password_manager` на рабочий стол или в удобное место
3. **Открой Command Prompt** (cmd) от имени администратора:
   - Нажми `Win + X`
   - Выбери "Terminal (Admin)" или "Command Prompt (Admin)"

### Шаг 2: Установка Python (если нет)

1. Открой браузер, перейди на https://python.org
2. Скачай **Python 3.12** для Windows
3. Запусти установщик
4. ✅ Поставь галочку **"Add Python to PATH"**
5. Нажми **"Install Now"**

### Шаг 3: Сборка приложения

1. **Открой Command Prompt** (cmd)
2. **Перейди в папку:**
   ```cmd
   cd Desktop\password_manager
   ```

3. **Создай виртуальное окружение:**
   ```cmd
   python -m venv venv
   ```

4. **Активируй его:**
   ```cmd
   venv\Scripts\activate
   ```
   (должно появиться `(venv)` в начале строки)

5. **Установи зависимости:**
   ```cmd
   pip install -r requirements.txt
   ```

6. **Запусти сборку:**
   ```cmd
   build_windows.bat
   ```

   Дождись окончания (2-5 минут)

### Шаг 4: Копирование на флешку

После сборки в папке появится `dist\PasswordManager\`

**Скопируй на флешку:**
- **Вариант 1:** Всю папку `dist\PasswordManager\` (~150 MB)
- **Вариант 2:** Только `dist\PasswordManager\PasswordManager.exe` (~15 MB)

---

## ✅ Использование на любом Windows ПК:

1. **Вставь флешку** в компьютер
2. **Запусти** `PasswordManager.exe`
3. **Введи мастер-пароль** (или создай новый при первом запуске)

---

## 📊 Структура после сборки (Windows):

```
password_manager/
├── dist/
│   └── PasswordManager/
│       ├── PasswordManager.exe    # ← Запускать это!
│       ├── библиотеки...          # Файлы приложения
│       └── passwords.db           # Создаётся при первом запуске
├── venv/                          # Виртуальное окружение
├── build_windows.bat
├── requirements.txt
└── ...исходные файлы
```

---

## 🔐 Важно:

1. **Мастер-пароль** — одинаковый на всех устройствах
2. **База данных** (`passwords.db`) создаётся в `Documents/PasswordManager/`
3. **Для переносимости** — копируй базу данных на флешку вместе с приложением

---

## ❓ Если что-то не работает:

### "Python не найден"
- Установи Python с https://python.org
- Перезапусти Command Prompt

### "pip не найден"
```cmd
python -m pip install -r requirements.txt
```

### Ошибка при сборке
- Убедись что все зависимости установлены:
  ```cmd
  pip install --upgrade pip
  pip install -r requirements.txt
  build_windows.bat
  ```

### Антивирус блокирует
- Добавь исключение для папки с приложением
- Или временно отключи антивирус при сборке

---

## 🚀 Быстрый старт (для опытных):

```cmd
cd Desktop\password_manager
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
build_windows.bat

REM Готово! Копируй dist\PasswordManager на флешку
```
