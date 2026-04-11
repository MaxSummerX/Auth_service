#!/bin/bash
set -e

echo "Запускаем миграцию..."
uv run alembic upgrade head

echo "Создаем роли и доступы..."
uv run python -m scripts.init_app

echo "Старт приложения..."
uv run uvicorn app.main:app --host 0.0.0.0 --port 8000
