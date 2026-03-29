#!/bin/bash
# Скрипт сборки приложения для macOS (.app)
# Запускать в виртуальном окружении

echo "🔐 Сборка менеджера паролей для macOS..."

# Активируем venv если не активировано
if [ -z "$VIRTUAL_ENV" ]; then
    source venv/bin/activate
fi

# Удаляем старые сборки
rm -rf dist build __pycache__ *.spec

# Сборка через PyInstaller с иконкой
pyinstaller \
    --name "PasswordManager" \
    --windowed \
    --onedir \
    --icon=app_icon.icns \
    --add-data "password_manager.py:." \
    --osx-bundle-identifier "com.passwordmanager.app" \
    --hidden-import cryptography \
    gui_password_manager.py

# Проверка успеха
if [ -d "dist/PasswordManager.app" ]; then
    echo "✅ Сборка завершена!"
    echo "📦 Приложение: dist/PasswordManager.app"
    echo ""
    echo "Для установки:"
    echo "1. Скопируйте PasswordManager.app в Applications или на флешку"
    echo "2. При первом запуске может потребоваться:"
    echo "   System Settings → Privacy & Security → Allow Anyway"
else
    echo "❌ Ошибка сборки!"
    exit 1
fi
