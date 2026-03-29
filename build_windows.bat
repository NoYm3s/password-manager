@echo off
REM Скрипт сборки приложения для Windows (.exe)
REM Запускать в виртуальном окружении

echo 🔐 Сборка менеджера паролей для Windows...

REM Активируем venv если не активировано
if "%VIRTUAL_ENV%"=="" (
    call venv\Scripts\activate.bat
)

REM Удаляем старые сборки
if exist dist rmdir /s /q dist
if exist build rmdir /s /q build
if exist *.spec del /q *.spec

REM Сборка через PyInstaller с иконкой
pyinstaller ^
    --name "PasswordManager" ^
    --windowed ^
    --onedir ^
    --icon=app_icon.ico ^
    --add-data "password_manager.py;." ^
    --hidden-import cryptography ^
    gui_password_manager.py

REM Проверка успеха
if exist "dist\PasswordManager\PasswordManager.exe" (
    echo ✅ Сборка завершена!
    echo 📦 Приложение: dist\PasswordManager\PasswordManager.exe
    echo.
    echo Для использования на флешке:
    echo 1. Скопируйте ВСЮ папку PasswordManager на флешку
    echo 2. Приложение создаст passwords.db в той же папке
    echo.
    echo ИЛИ скопируйте только PasswordManager.exe - база будет в той же папке
) else (
    echo ❌ Ошибка сборки!
    exit /b 1
)
