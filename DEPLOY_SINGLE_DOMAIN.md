# Деплой проекта на одном домене (Docker)

Инструкция для случая, когда сайт и админка должны быть доступны по одному
домену, например `https://poetrysite.ru`.

## Как устроено

В проекте три контейнера:

```
Браузер
  │
  ▼
frontend (nginx)  ── /            → статика фронтенда
  │                ── /api/...     → web:8000 (FastAPI)
  │                ── /admin/...   → web:8000 (SQLAdmin)
  ▼
web (FastAPI) ──► db (PostgreSQL)
```

- `frontend` — nginx: раздаёт собранный фронтенд и проксирует `/api` и `/admin`.
- `web` — backend FastAPI + админка. Наружу не публикуется.
- `db` — PostgreSQL. Наружу не публикуется.

Итоговые адреса:

```
Сайт:    http://<IP-сервера>            (или порт из WEB_PORT)
Админка:  http://<IP-сервера>/admin
Логин/пароль админки по умолчанию: admin / admin
```

> Порты не путаем: `5432` — это PostgreSQL, `5173` — только dev-сервер Vite.
> Админка всегда на том же домене по пути `/admin`.

---

## Быстрый запуск (без домена, по IP)

1. На сервере с Docker и Docker Compose скопируйте проект.

2. Создайте `.env`:

   ```bash
   cp .env.example .env
   ```

   Минимум, что стоит изменить:

   ```env
   DB_NAME=poetry_db
   DB_USER=poetry
   DB_PASS=замените_на_надёжный_пароль
   DB_HOST=db
   DB_PORT=5432

   WEB_PORT=80

   VITE_API_URL=/

   SECRET_KEY=замените_на_длинную_случайную_строку
   ALGORITHM=HS256
   ACCESS_TOKEN_EXPIRE_MINUTES=30
   ```

   Сгенерировать `SECRET_KEY`:

   ```bash
   python -c "import secrets; print(secrets.token_urlsafe(48))"
   ```

3. Запустите:

   ```bash
   docker compose up -d --build
   ```

   При первом старте контейнер `web` сам создаёт таблицы в PostgreSQL
   (без удаления данных).

4. Откройте:

   - сайт: `http://<IP-сервера>` (если `WEB_PORT=80`);
   - админка: `http://<IP-сервера>/admin` (`admin` / `admin`).

Полезные команды:

```bash
docker compose ps
docker compose logs -f web
docker compose logs -f frontend
docker compose down          # остановить
docker compose down -v       # остановить и удалить базу
```

---

## Домен и HTTPS

Есть два простых варианта.

### Вариант A. nginx на хосте + Certbot (рекомендуется)

Контейнер `frontend` слушает `WEB_PORT` (по умолчанию 80). Если 80 занят
хостовым nginx, поставьте в `.env`:

```env
WEB_PORT=8080
```

и перезапустите:

```bash
docker compose up -d
```

Затем настройте nginx на хосте. `/etc/nginx/sites-available/poetrysite`:

```nginx
server {
    listen 80;
    server_name poetrysite.ru www.poetrysite.ru;

    location / {
        proxy_pass http://127.0.0.1:8080;   # WEB_PORT из .env
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

```bash
sudo ln -s /etc/nginx/sites-available/poetrysite /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

HTTPS через Certbot:

```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d poetrysite.ru -d www.poetrysite.ru
```

Админка будет доступна по `https://poetrysite.ru/admin`.

### Вариант B. Сразу открыть 80/443 из контейнера

Можно оставить `WEB_PORT=80` и добавить TLS-сертификаты в контейнер
`frontend` (монтирование сертификатов + `listen 443 ssl` в
`PoetrySyte-Frontend/nginx.conf`). Для Certbot это менее удобно, поэтому для
простого старта рекомендуем вариант A.

---

## Проверка

```bash
# API
curl -i http://<IP-сервера>/api/poetry/v1/feed_poetry/

# Админка (ожидаем 302 на /admin/login)
curl -i http://<IP-сервера>/admin/
```

В браузере: `http://<IP-сервера>/admin` → `admin` / `admin`.

---

## Если что-то не работает

**`db` падает / `web` не стартует**
Проверьте `.env` и логи:

```bash
docker compose logs db
docker compose logs web
```

Убедитесь, что `DB_USER`, `DB_PASS`, `DB_NAME` заданы (или используются
значения по умолчанию `poetry` / `poetry` / `poetry_db`).

**502 Bad Gateway в браузере**
`web` ещё не поднялся или упал:

```bash
docker compose ps
docker compose logs -f web
```

**Админка редиректит на `http://` вместо `https://`**
Убедитесь, что при проксировании передаётся `X-Forwarded-Proto $scheme`
(см. конфиг nginx выше). Внутренний nginx контейнера уже прокидывает его в
backend.

**`/admin` отдаёт 404, а `/admin/` работает**
Открывайте `https://domain/admin/`. Можно добавить редирект в nginx хоста:

```nginx
location = /admin {
    return 301 /admin/;
}
```

**Фронтенд стучится на `localhost:8000`**
Пересоберите фронтенд с `VITE_API_URL=/`:

```bash
docker compose build frontend --no-cache
docker compose up -d frontend
```

**Не грузятся стили админки**
Проверьте, что `location /admin` проксирует весь префикс (включая
`/admin/statics`), а не только `/admin/`.

---

## Перед публикацией

1. Смените `admin` / `admin` в `app/admin.py`
   (константы `ADMIN_USERNAME` и `ADMIN_PASSWORD`).
2. Задайте надёжные `DB_PASS` и `SECRET_KEY` в `.env`.
3. Не публикуйте наружу порты `5432` (PostgreSQL) и `8000` (backend) —
   в текущем `docker-compose.yml` они и так не проброшены.
4. Регулярно делайте бэкап volume `postgres_data`.
