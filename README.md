# Authorization System

Система авторизации и аутентификации с ролевым доступом, защитой от кражи токенов через Redis whitelist/blacklist и обнаружением компрометации сессий.

```
user >- role -< permission >- resource
```

## Архитектура

- **RBAC** — доступ к ресурсам определяется ролью и правами
- **Whitelist** (Redis DB 1) — хранит один валидный refresh-токен на пользователя
- **Blacklist** (Redis DB 2) — отозванные access-токены
- **Compromised** (Redis DB 1) — флаг компрометации сессии при обнаружении кражи

## Выбор способа доступа к контенту

Используется **FastAPI Dependency Injection** (`require_permission(resource, action)`). Проверка прав выполняется на уровне роута перед обработчиком. Выбран вместо middleware, потому что применяется точечно — публичные endpoints (`/login`, `/register`) не нужно исключать вручную. Плюс FastAPI автоматически передаёт текущего пользователя в зависимость.

При появлении реальных сервисов (documents, tasks) проверку прав можно перенести на сервисный слой — одна точка входа в бизнес-логику, невозможно обойти проверку случайно. Ownership («только свои ресурсы») добавляется там же: RBAC отсекает тех, у кого нет доступа к типу ресурса, ownership проверяет принадлежность конкретного экземпляра. Роль с правом `write` может работать с чужими ресурсами, остальные — только со своими.

## Утечки токенов и защита

**Векторы утечки:** XSS (localStorage), перехват по HTTP, вредоносные расширения браузера.

**Обнаружение кражи:** ротация refresh-токена. При каждом обмене старый refresh инвалидируется. Если кто-то использует старый — его JTI не совпадает с whitelist → кража.

**Реакция:** `revoke_session()` — удаляется whitelist (refresh мёртв) + ставится флаг `compromised` (все access отклоняются). Пользователь и злоумышленник отрезаны до повторного ввода пароля.

**Защита:** короткий TTL access (30 мин), bcrypt для паролей, Redis whitelist/blacklist/compromised.

## Запуск через Docker

### 1. Настройка окружения

```bash
cp env.example .env
```

Обязательно измените:
- `DATABASE_PASSWORD` — пароль от БД
- `SECRET_KEY` — секретный ключ для JWT
- `REDIS_PASSWORD` — пароль от Redis
- `ADMIN_EMAIL` — email администратора
- `ADMIN_PASSWORD` — пароль администратора

Генерация ключа:

```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

### 2. Сборка и запуск

```bash
docker compose up -d --build
```

Миграции, создание ролей и seeding admin-пользователя выполняются автоматически в entrypoint.

Остановка:

```bash
docker compose down
```

## Локальная разработка

### 1. Настройка окружения

```bash
cp env.example .env
# Заполните .env (см. выше)
```

### 2. Запуск зависимостей (PostgreSQL + Redis)

```bash
docker compose up -d db redis
```

### 3. Установка зависимостей

```bash
uv sync
```

### 4. Миграции

```bash
uv run alembic upgrade head
```

### 5. Создание ролей и администратора

```bash
uv run python -m scripts.init_app
```

### 6. Запуск приложения

```bash
uv run uvicorn app.main:app --host localhost --port 8000 --reload
```
