# 📦 Инструкция по сборке и запуску

## 🚀 Быстрый запуск (без сборки)

### macOS / Linux
```bash
cd /Users/noym3s/password_manager
./run_gui.sh
```

### Windows
```cmd
cd password_manager
venv\Scripts\activate
python gui_password_manager.py
```

---

## 🛠️ Сборка отдельного приложения

### Подготовка

1. Установите зависимости (если еще не установлены):
```bash
cd /Users/noym3s/password_manager
source venv/bin/activate
pip install -r requirements.txt
```

---

### 🍎 Сборка для macOS (.app)

```bash
./build_macos.sh
```

**Результат:** `dist/Password Manager.app`

**Как использовать:**
1. Скопируйте `Password Manager.app` в Applications или на флешку
2. При первом запуске macOS может показать предупреждение:
   - Откройте **System Settings → Privacy & Security**
   - Нажмите **Allow Anyway**
3. Приложение создаст `passwords.db` в той же папке

**На флешке:**
- Просто скопируйте `.app` файл на флешку
- База данных создастся автоматически при первом запуске

---

### 🪟 Сборка для Windows (.exe)

**Требования:** Python 3.10+, установленный на Windows

1. Скопируйте папку `password_manager` на Windows ПК
2. Откройте Command Prompt от имени администратора
3. Выполните:

```cmd
cd password_manager
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
build_windows.bat
```

**Результат:** `dist\PasswordManager.exe`

**Как использовать:**
1. Скопируйте `PasswordManager.exe` в любое место или на флешку
2. Запустите двойным кликом
3. Приложение создаст `passwords.db` в той же папке

**На флешке:**
- Скопируйте `PasswordManager.exe` на флешку
- Приложение готово к использованию на любом Windows ПК

---

## 📁 Структура после сборки

```
password_manager/
├── gui_password_manager.py    # GUI версия
├── password_manager.py        # CLI версия (ядро)
├── run_gui.sh                 # Запуск GUI (macOS/Linux)
├── launch.sh                  # Запуск CLI (macOS/Linux)
├── build_macos.sh             # Сборка .app
├── build_windows.bat          # Сборка .exe
├── requirements.txt           # Зависимости
├── venv/                      # Виртуальное окружение
└── dist/                      # Готовые приложения (после сборки)
    ├── Password Manager.app   # macOS
    └── PasswordManager.exe    # Windows
```

---

## 🔑 Важные заметки

1. **Мастер-пароль** — храните в надежном месте! Без него нельзя восстановить доступ.

2. **База данных** (`passwords.db`) создается в той же папке, где запущено приложение.

3. **Для флешки:**
   - macOS: скопируйте `.app` файл
   - Windows: скопируйте `.exe` файл
   - База данных создастся автоматически при первом запуске

4. **Кроссплатформенность:**
   - База данных совместима между macOS и Windows
   - Можно использовать одну флешку на разных системах

---

## ❓ Troubleshooting

### macOS: "App can't be opened"
1. Откройте **System Settings → Privacy & Security**
2. Найдите сообщение о блокировке
3. Нажмите **Allow Anyway**

### Windows: "Missing DLL"
Запустите с правами администратора или переустановите Visual C++ Redistributable

### Ошибка при сборке
Убедитесь, что все зависимости установлены:
```bash
pip install --upgrade pip
pip install -r requirements.txt
```
