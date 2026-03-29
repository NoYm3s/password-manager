# 📁 Как скинуть приложение на флешку

## 🍎 macOS

### После сборки (`./build_macos.sh`):

1. **Вставьте флешку** в Mac
2. **Откройте Finder** → найдите вашу флешку
3. **Скопируйте** папку:
   ```
   /Users/noym3s/password_manager/dist/PasswordManager.app
   ```
   на флешку

4. **Готово!** Теперь можете запустить приложение с флешки на любом Mac

### ⚠️ Первый запуск на macOS:
- Может появиться предупреждение "Не удалось открыть..."
- Решение: **System Settings → Privacy & Security → Allow Anyway**
- Или: кликните правой кнопкой → Open → Open

---

## 🪟 Windows

### Сборка на Windows:

1. **Скопируйте папку** `password_manager` на Windows ПК
2. **Откройте Command Prompt** в папке
3. **Выполните:**
   ```cmd
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   build_windows.bat
   ```

4. **После сборки** скопируйте на флешку:
   - **Вариант 1 (рекомендуется):** всю папку `dist\PasswordManager`
   - **Вариант 2:** только `dist\PasswordManager\PasswordManager.exe`

### Использование:
- Вставьте флешку в любой Windows ПК
- Запустите `PasswordManager.exe`
- Приложение создаст `passwords.db` в той же папке

---

## 🔄 Кроссплатформенность

✅ **База данных совместима** между macOS и Windows!

Можете:
- Создать базу на Mac
- Открыть на Windows (и наоборот)

**Важно:** база данных (`passwords.db`) создаётся в той же папке, где запущено приложение.

---

## 📦 Что на флешке

### macOS:
```
USB-флешка/
└── PasswordManager.app    # ~100 MB
```

### Windows:
```
USB-флешка/
└── PasswordManager/
    ├── PasswordManager.exe    # ~15 MB
    ├── библиотеки...          # остальные файлы
    └── passwords.db           # создаётся при первом запуске
```

---

## 🔐 Важно

- **Мастер-пароль одинаковый** на всех устройствах
- **База данных** хранится рядом с приложением
- **Сделайте резервную копию** `passwords.db` отдельно!

---

## 🚀 Быстрый старт после установки на флешку

### macOS:
1. Вставить флешку
2. Открыть `PasswordManager.app`
3. Ввести мастер-пароль

### Windows:
1. Вставить флешку
2. Запустить `PasswordManager.exe`
3. Ввести мастер-пароль
