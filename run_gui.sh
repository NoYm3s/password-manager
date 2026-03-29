#!/bin/bash
# Быстрый запуск GUI версии (без сборки)

cd /Users/noym3s/password_manager

if [ ! -d "venv" ]; then
    echo "❌ Виртуальное окружение не найдено!"
    echo "Создайте: python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt"
    exit 1
fi

source venv/bin/activate
python gui_password_manager.py
