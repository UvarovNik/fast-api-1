# Домашнее задание к лекции «Создание REST API на FastApi» часть 1

Инструкцию по сдаче домашнего задания Вы найдете на главной странице репозитория.

# Задание 
Вам нужно написать на fastapi и докеризировать сервис объявлений купли/продажи.

У объявлений должны быть следующие поля:
 - заголовок
 - описание
 - цена
 - автор
 - дата создания

Должны быть реализованы следующе методы:
 - Создание: `POST /advertisement`
 - Обновление: `PATCH /advertisement/{advertisement_id}`
 - Удаление: `DELETE /advertisement/{advertisement_id}`
 - Получение по id: `GET  /advertisement/{advertisement_id}`
 - Поиск по полям: `GET /advertisement?{query_string}`

Авторизацию и аутентификацию реализовывать **не нужно**

## Структура проекта

- `app/main.py` — FastAPI-приложение и маршруты API
- `app/models.py` — SQLAlchemy-модель `Advertisement`
- `app/schemas.py` — Pydantic-схемы запросов и ответов
- `app/database.py` — асинхронное подключение к БД и создание таблиц
- `app/config.py` — конфигурация через переменные окружения (`DATABASE_URL`)
- `Dockerfile` — образ приложения
- `docker-compose.yml` — запуск сервиса вместе с PostgreSQL 16

## Запуск через Docker Compose

```bash
docker compose up --build -d
```

После запуска:
- API доступен по адресу `http://localhost:8000`
- Интерактивная документация Swagger UI: `http://localhost:8000/docs`
- Проверка состояния: `http://localhost:8000/health`

Остановка контейнеров:

```bash
docker compose down
```

Для полного удаления вместе с томом базы данных:

```bash
docker compose down -v
```

## Запуск только образа приложения (SQLite)

Если переменная окружения `DATABASE_URL` не задана, по умолчанию используется локальная SQLite-база (`sqlite+aiosqlite:///./advertisements.db`):

```bash
docker build -t advertisements-api .
docker run --rm -p 8000:8000 advertisements-api
```

## Примеры запросов

### Создание объявления (`POST /advertisement`)

```bash
curl -X POST http://localhost:8000/advertisement \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Продам велосипед",
    "description": "Горный велосипед в отличном состоянии",
    "price": 25000.50,
    "author": "Иван"
  }'
```

### Получение по ID (`GET /advertisement/{advertisement_id}`)

```bash
curl http://localhost:8000/advertisement/1
```

### Поиск по полям (`GET /advertisement?...`)

Поддерживаемые параметры запроса:
- `title` — поиск по подстроке заголовка (без учёта регистра)
- `description` — поиск по подстроке описания (без учёта регистра)
- `author` — поиск по подстроке автора (без учёта регистра)
- `price` — точная цена
- `min_price`, `max_price` — диапазон цены
- `created_from`, `created_to` — диапазон даты создания (ISO 8601)
- `limit` (1–500, по умолчанию 100), `offset` (по умолчанию 0)

```bash
curl "http://localhost:8000/advertisement?title=велосипед&max_price=30000"
```

### Обновление (`PATCH /advertisement/{advertisement_id}`)

```bash
curl -X PATCH http://localhost:8000/advertisement/1 \
  -H "Content-Type: application/json" \
  -d '{"price": 22000}'
```

### Удаление (`DELETE /advertisement/{advertisement_id}`)

```bash
curl -X DELETE http://localhost:8000/advertisement/1
```

## Структура проекта

- `app/main.py` — FastAPI-приложение и маршруты API
- `app/models.py` — SQLAlchemy-модель `Advertisement`
- `app/schemas.py` — Pydantic-схемы запросов и ответов
- `app/database.py` — асинхронное подключение к БД и создание таблиц
- `app/config.py` — конфигурация через переменные окружения (`DATABASE_URL`)
- `Dockerfile` — образ приложения
- `docker-compose.yml` — запуск сервиса вместе с PostgreSQL 16

## Запуск через Docker Compose

```bash
docker compose up --build -d
```

После запуска:
- API доступен по адресу `http://localhost:8000`
- Интерактивная документация Swagger UI: `http://localhost:8000/docs`
- Проверка состояния: `http://localhost:8000/health`

Остановка контейнеров:

```bash
docker compose down
```

Для полного удаления вместе с томом базы данных:

```bash
docker compose down -v
```

## Запуск только образа приложения (SQLite)

Если переменная окружения `DATABASE_URL` не задана, по умолчанию используется локальная SQLite-база (`sqlite+aiosqlite:///./advertisements.db`):

```bash
docker build -t advertisements-api .
docker run --rm -p 8000:8000 advertisements-api
```

## Примеры запросов

### Создание объявления (`POST /advertisement`)

```bash
curl -X POST http://localhost:8000/advertisement \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Продам велосипед",
    "description": "Горный велосипед в отличном состоянии",
    "price": 25000.50,
    "author": "Иван"
  }'
```

### Получение по ID (`GET /advertisement/{advertisement_id}`)

```bash
curl http://localhost:8000/advertisement/1
```

### Поиск по полям (`GET /advertisement?...`)

Поддерживаемые параметры запроса:
- `title` — поиск по подстроке заголовка (без учёта регистра)
- `description` — поиск по подстроке описания (без учёта регистра)
- `author` — поиск по подстроке автора (без учёта регистра)
- `price` — точная цена
- `min_price`, `max_price` — диапазон цены
- `created_from`, `created_to` — диапазон даты создания (ISO 8601)
- `limit` (1–500, по умолчанию 100), `offset` (по умолчанию 0)

```bash
curl "http://localhost:8000/advertisement?title=велосипед&max_price=30000"
```

### Обновление (`PATCH /advertisement/{advertisement_id}`)

```bash
curl -X PATCH http://localhost:8000/advertisement/1 \
  -H "Content-Type: application/json" \
  -d '{"price": 22000}'
```

### Удаление (`DELETE /advertisement/{advertisement_id}`)

```bash
curl -X DELETE http://localhost:8000/advertisement/1
```
