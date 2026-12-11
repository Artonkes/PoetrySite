# PoetrySite

Сайт для публикации и чтения стихов.  
Простая платформа, где авторы выкладывают свои произведения, а читатели находят и читают поэзию.

### Технологии
- Фреймворк: **FastAPI**
- ORM: **SQLAlchemy**
- База данных: **PostgreSQL**
- Миграции: **Alembic**
- Пакетный менеджер: **uv**

### Структура проекта

```
PoetrySite/
├── app/
│   ├── api/          # роутеры FastAPI
│   ├── Models/       # SQLAlchemy модели
│   ├── Schemas/      # Pydantic схемы
│   ├── Services/     # бизнес-логика
│   └── DataBase/     # подключение к БД, init_db.py
├── Alembic/       # Alembic: файлы миграций
│   ├── env.py
│   ├── script.py.mako
│   └── versions/
├── alembic.ini       # конфигурация Alembic
├── main.py           # точка входа FastAPI
├── .env.example
├── docker-compose.yml
├── uv.lock # файл с зависимостями
└── README.md
```

### Текущий статус

| Функционал                        | Статус        |
|-----------------------------------|---------------|
| Регистрация / вход + JWT          | Сделано       |
| CRUD стихотворений                | Сделано       |
| Оценка стихов (лайк / дизлайк)    | Сделано       |
| Настройка Docker                  | Сделано       |
| Подключение к Redis               | Запланировано |
| Тесты                             | Запланировано |

### Запуск проекта

1. Клонируем репозиторий
```bash
git clone https://github.com/Artonkes/PoetrySite.git
cd PoetrySite
```

2. Настраиваем .env
```bash
cp .env.example .env
```
Отредактируй `.env` (обязательно SECRET_KEY и данные БД).

#### Через uv

```bash
# Установка uv (если нужно)
curl -LsSf https://astral.sh/uv/install.sh | sh

uv sync
uv run python -m app.init_db       # создать таблицы (локально — SQLite)
uv run main.py                     # запуск
```

→ http://127.0.0.1:8000/docs
→ Админка: http://127.0.0.1:8000/admin (`admin` / `admin`)

#### Через Docker

```bash
cp .env.example .env               # при необходимости отредактируйте
docker compose up -d --build
```

Сайт: **http://localhost**
Админка: **http://localhost/admin** (`admin` / `admin`)

Таблицы создаются автоматически при старте контейнера `web`.
Данные PostgreSQL хранятся в volume `postgres_data`.

Остановить: `docker compose down`
Остановить и удалить базу: `docker compose down -v`

Подробная инструкция по деплою на одном домене — в
[`DEPLOY_SINGLE_DOMAIN.md`](DEPLOY_SINGLE_DOMAIN.md).

