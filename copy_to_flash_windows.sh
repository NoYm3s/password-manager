#!/bin/bash
# Скрипт копирования файлов для Windows сборки на флешку

# Определяем путь к флешке (измени на свой)
FLASH_DRIVE="/Volumes"

echo "📁 Копирование файлов для Windows сборки..."
echo ""

# Создаём папку на флешке
DEST="$FLASH_DRIVE/password_manager_windows"
mkdir -p "$DEST"

# Копируем файлы
FILES=(
    "build_windows.bat"
    "requirements.txt"
    "gui_password_manager.py"
    "password_manager.py"
    "app_icon.ico"
    "WINDOWS_FLASH_DRIVE.md"
    "README.md"
)

for file in "${FILES[@]}"; do
    if [ -f "$file" ]; then
        cp "$file" "$DEST/"
        echo "✅ Скопировано: $file"
    else
        echo "❌ Не найдено: $file"
    fi
done

echo ""
echo "✅ Готово!"
echo "📦 Файлы скопированы в: $DEST"
echo ""
echo "📝 Инструкция:"
echo "   1. Вставь флешку в Windows ПК"
echo "   2. Скопируй папку password_manager_windows на компьютер"
echo "   3. Следуй инструкции в WINDOWS_FLASH_DRIVE.md"
