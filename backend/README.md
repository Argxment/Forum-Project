# SocialNetwork API

Python 3.12+, команды PowerShell из каталога `backend`. При первом запуске:

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements-dev.txt
Copy-Item .env.example .env
.venv\Scripts\python -c "import secrets; print(secrets.token_urlsafe(48))"
```

Вставьте сгенерированное значение в `SECRET_KEY` в `.env` (минимум 32 символа).
В `CORS_ORIGINS` перечислите через запятую разрешённые адреса frontend со схемой и портом.
Переменные окружения имеют приоритет над `.env`.

```powershell
.venv\Scripts\python -m uvicorn app.main:app --reload
```

[Swagger](http://127.0.0.1:8000/docs), [OpenAPI](http://127.0.0.1:8000/openapi.json)
и [проверка процесса](http://127.0.0.1:8000/api/v1/health) доступны без подключения к БД.
Перед работой с данными выполните [настройку PostgreSQL и миграции](DATABASE.md).
Приложение не создаёт таблицы при старте.

## Проверка без PostgreSQL

Тесты используют отдельные временные SQLite-файлы и случайный ключ, `.env` не требуется.

```powershell
.venv\Scripts\python -m pytest -q
.venv\Scripts\ruff check app
.venv\Scripts\ruff format --check app
```

Чтобы вручную проверить API через Swagger на новой локальной SQLite,
выполните в отдельном PowerShell из `backend` после настройки `SECRET_KEY`:

```powershell
$env:DATABASE_URL = 'sqlite:///./.venv/social.db'
.venv\Scripts\python -m alembic upgrade head
.venv\Scripts\python -m uvicorn app.main:app
```

Демо-база остаётся в `.venv`. Закройте этот PowerShell для возврата к настройкам `.env`.

1. `POST /api/v1/auth/register` — JSON с `email`, `username` (3–30 латинских букв, цифр или `_`), `password` (8–128 символов) и необязательным `display_name`. Ответ 201. Email и username сохраняются в нижнем регистре. Подтверждение почты не требуется.
2. `POST /api/v1/auth/login` — JSON с `login` (email или username) и `password`. Скопируйте `access_token` в **Authorize**. Срок действия по умолчанию — 30 минут.
3. `GET /api/v1/auth/me` — данные владельца токена. Вне Swagger передавайте `Authorization: Bearer <access_token>`.

Ошибки имеют поле `detail`: 401 — неверные данные входа или токен, 409 — занятый email или username, 422 — ошибка валидации.

## Публичное API для frontend

Все пути ниже относительно `/api/v1`. Гости могут читать данные. Для изменений передавайте Bearer JWT. Без токена `is_liked` и `is_following` равны `false`. Email доступен только владельцу через `/auth/me` и при регистрации.

| Ресурс | Методы и данные |
|---|---|
| `/users/search?q=...`, `/users/{id}` | GET: поиск по части имени или username, профиль со счётчиками |
| `/users/me` | PATCH: `display_name`, `bio`, `avatar_url` (http/https); для очистки последних двух передайте null |
| `/users/{id}/followers`, `/users/{id}/following` | GET: подписчики и подписки |
| `/users/{id}/follow`, `/posts/{id}/like` | POST добавить, DELETE снять; повтор безопасен, ответ 204 |
| `/posts`, `/users/{id}/posts` | GET: общая лента или записи автора, новые сверху |
| `/posts`, `/posts/{id}/comments` | POST: `{"content":"Текст"}` от 1 до 10000 символов, ответ 201 |
| `/posts/{id}` | GET, PATCH с `content`, DELETE (204) |
| `/posts/{id}/comments`, `/comments/{id}` | GET списка в хронологическом порядке, DELETE одного комментария (204) |

Списки — JSON-массивы, `limit` от 1 до 100 (по умолчанию 20), `offset` от 0. Время в UTC. Для изменений автор определяется по JWT. Самоподписка — 400, изменение чужой записи — 403, отсутствующая запись — 404. Точные схемы полей доступны в `/openapi.json`.

## Для команды

Добавляйте маршруты в `app/api/v1/endpoints` и подключайте в `app/api/v1/router.py`.
Префикс `/api/v1` уже назначен. Схемы Pydantic находятся в `app/schemas`, бизнес-логика в `app/services`.
Для защищённых обработчиков используйте `user: CurrentUser` из `app.core.dependencies`,
для синхронной сессии — `db: DbSession` из `app.db.session`. Сервис фиксирует изменения через `db.commit()`.
Модели наследуют `app.db.base.Base`. Для миграции `users` используйте `app.models.user.User`
(BIGSERIAL, уникальные email и username, TIMESTAMPTZ). Импортируйте модели до чтения `Base.metadata` в Alembic.
