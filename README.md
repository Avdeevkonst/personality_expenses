## Описание

Небольшой сервис для учета расходов на FastAPI + SQLAlchemy (async) + PostgreSQL.
Сервис предоставляет REST API для:
- создания/чтения/обновления/удаления категорий;
- создания расходов;
- аналитики расходов по месяцам с агрегированием по комментариям и категориям.

Базовый префикс всех маршрутов: `/expenses`.

## Технологии
- FastAPI
- SQLAlchemy 2.x (async) + asyncpg
- Alembic (миграции)
- Pydantic / pydantic-settings
- Uvicorn
- loguru

## Быстрый старт (Docker)

Требуется внешний PostgreSQL (локальный или в контейнере). По умолчанию приложение ожидает базу с параметрами:
- PG_HOST=postgres
- PG_PORT=5432
- PG_NAME=expenses
- PG_USER=postgres
- PG_PASS=<your_password>

Если у вас нет контейнера с именем `postgres`, поднимите свой или переопределите переменные окружения. Например, локальный PostgreSQL в Docker:
```bash
# Создать volume и запустить PostgreSQL (пароль и имя базы на ваше усмотрение)
docker run -d --name postgres \
  -e POSTGRES_PASSWORD=<your_password> \
  -e POSTGRES_DB=expenses \
  -p 5432:5432 \
  -v pgdata:/var/lib/postgresql/data \
  postgres:16
```

Запуск приложения (порт 8001):
```bash
# В корне проекта
docker compose up --build
```
После старта API будет доступно на `http://localhost:8001`.

Интерактивная документация (Swagger UI):
- `http://localhost:8001/docs`

## Локальный запуск без Docker

Требуется Python 3.13+. Зависимости управляются через `uv`.
```bash
# Установите uv, если не установлен
curl -LsSf https://astral.sh/uv/install.sh | sh

# Установка зависимостей
uv sync

# Экспортируйте переменные окружения, если используете не-дефолтную БД
export PG_HOST=localhost
export PG_PORT=5432
export PG_NAME=expenses
export PG_USER=postgres
export PG_PASS=<your_password>

# Запуск dev-сервера
uv run uvicorn src.main:app --reload --port 8001
```

## Переменные окружения
Определяются в `src/common/config.py` (pydantic-settings):
- PG_HOST (по умолчанию: postgres)
- PG_PORT (по умолчанию: 5432)
- PG_NAME (по умолчанию: expenses)
- PG_USER (по умолчанию: postgres)
- PG_PASS (пароль пользователя БД)

Эти переменные формируют URL:
`postgresql+asyncpg://{PG_USER}:{PG_PASS}@{PG_HOST}:{PG_PORT}/{PG_NAME}`

## Миграции БД (Alembic)
Alembic использует `alembic.ini` и переменную `DATABASE_URL`. В `alembic.ini` указано:
```
sqlalchemy.url = %(DATABASE_URL)s?async_fallback=True
```
Это позволяет использовать async URL. Пример экспорта и запуска миграций:
```bash
# Совпадает с приложением
export DATABASE_URL="postgresql+asyncpg://postgres:<your_password>@localhost:5432/expenses"

# Применить миграции
uv run alembic upgrade head

# Создать новую миграцию (если меняете модели)
uv run alembic revision -m "message" --autogenerate
```
Миграции лежат в `alembic/versions/`.

## Структура проекта
```text
src/
  main.py            # точка входа FastAPI, подключение роутов и middleware
  routers.py         # все HTTP-роуты
  services.py        # бизнес-логика и агрегации
  models.py          # SQLAlchemy модели (Category, Expenses)
  common/
    config.py        # настройки/окружение
    db.py            # Unit of Work, сессии, базовый CRUD
    models.py        # базовые классы (Base, миксины)
    schemas.py       # Pydantic-схемы запросов/ответов
```

## Модели данных (кратко)
- `Category`:
  - `id: UUID`
  - `name: str` (уникальное)
  - `comment: str | None`
  - `created_at`, `updated_at`
- `Expenses`:
  - `id: UUID`
  - `amount: float`
  - `comment: str`
  - `month: int` (номер месяца, 1–12)
  - `category_id: UUID` (FK → Category)
  - `created_at`, `updated_at`

## REST API
Базовый префикс: `/expenses`

### Категории
- POST `/category/create` — создать категорию
  - body:
    ```json
    { "name": "Продукты", "comment": "опционально" }
    ```
- PUT `/category/update` — обновить категорию по условиям
  - query/body:
    - body: как у create
    - query: одно из `{id, name}` (через Depends-схему `GetCategory`)
- GET `/category` — получить одну категорию по условиям (`id` или `name`)
- GET `/category/all` — получить список всех категорий
- DELETE `/category/delete` — удалить категорию по условиям (`id` или `name`)

### Расходы
- POST `/create` — создать расход
  - body:
    ```json
    {
      "amount": 1200.5,
      "comment": "Ася",
      "month": 9,
      "category_id": "<UUID категории>"
    }
    ```
- GET `/analyze/{month}` — аналитика за месяц
  - ответ: JSON с ключами-комментариями, где у каждого комментария есть:
    - `categories`: объект `{category_name: total_amount}`
    - `total_sum`: сумма по всем категориям для данного комментария
  - пример:
    ```json
    {
      "Ася": {
        "categories": {"Продукты": 3500.0, "Такси": 800.0},
        "total_sum": 4300.0
      },
      "Костя": {
        "categories": {"Продукты": 2000.0},
        "total_sum": 2000.0
      }
    }
    ```
- GET `/analyze/{month}/{name}` — сумма расходов за месяц для конкретного `comment`
  - ответ: число (float/int)

## Примеры запросов (curl)

```bash
# Создать категорию
curl -X POST http://localhost:8001/expenses/category/create \
  -H 'Content-Type: application/json' \
  -d '{"name":"Продукты","comment":"еда"}'

# Получить категорию по имени
curl 'http://localhost:8001/expenses/category?name=Продукты'

# Создать расход
curl -X POST http://localhost:8001/expenses/create \
  -H 'Content-Type: application/json' \
  -d '{
    "amount": 1200.5,
    "comment": "Ася",
    "month": 9,
    "category_id": "<UUID-из-ответа-создания-категории>"
  }'

# Аналитика за сентябрь
curl 'http://localhost:8001/expenses/analyze/9'

# Сумма за сентябрь по комменту "Ася"
curl 'http://localhost:8001/expenses/analyze/9/Ася'
```

## Логирование и заголовок x-process-time
Каждый HTTP-запрос логируется и в ответ добавляется заголовок `x-process-time` — время обработки запроса в секундах.

## Pre-commit (опционально)
В репозитории есть `.pre-commit-config.yaml`. Установить хуки:
```bash
uv run pre-commit install
uv run pre-commit run --all-files
```

## Полезные команды
```bash
# Запуск приложения (локально)
uv run uvicorn src.main:app --reload --port 8001

# Применить миграции
export DATABASE_URL="postgresql+asyncpg://postgres:password@localhost:5432/expenses"
uv run alembic upgrade head

# Создать новую миграцию
uv run alembic revision -m "init" --autogenerate
```

## Замечания
- В `docker-compose.yaml` сервис БД не добавлен намеренно — используйте свой PostgreSQL или добавьте сервис самостоятельно.
- При запуске в Docker удостоверьтесь, что `PG_HOST` доступен из контейнера приложения (например, контейнер с именем `postgres` в общей сети Docker).
