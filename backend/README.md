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
Для авторизации нужен `DATABASE_URL` и таблица `users`. PostgreSQL и миграции Alembic
готовит участник 3. Приложение не создаёт таблицы при старте.

## Проверка без PostgreSQL

Тесты используют отдельные временные SQLite-файлы и случайный ключ, `.env` не требуется.

```powershell
.venv\Scripts\python -m pytest -q
.venv\Scripts\ruff check app
.venv\Scripts\ruff format --check app
```

Чтобы вручную проверить авторизацию через Swagger до появления миграций,
выполните в отдельном PowerShell из `backend` после настройки `SECRET_KEY`:

```powershell
$env:DATABASE_URL = 'sqlite:///./.venv/demo.db'
.venv\Scripts\python -c "from sqlalchemy import create_engine; from app.models.user import User; User.__table__.create(create_engine('sqlite:///./.venv/demo.db'), checkfirst=True)"
.venv\Scripts\python -m uvicorn app.main:app
```

Демо-база остаётся в `.venv`. Закройте этот PowerShell для возврата к настройкам `.env`.

1. `POST /api/v1/auth/register` — JSON с `email`, `username` (3–30 латинских букв, цифр или `_`), `password` (8–128 символов) и необязательным `display_name`. Ответ 201. Email и username сохраняются в нижнем регистре. Подтверждение почты не требуется.
2. `POST /api/v1/auth/login` — JSON с `login` (email или username) и `password`. Скопируйте `access_token` в **Authorize**. Срок действия по умолчанию — 30 минут.
3. `GET /api/v1/auth/me` — данные владельца токена. Вне Swagger передавайте `Authorization: Bearer <access_token>`.

Ошибки имеют поле `detail`: 401 — неверные данные входа или токен, 409 — занятый email или username, 422 — ошибка валидации.

## Для команды

Добавляйте маршруты в `app/api/v1/endpoints` и подключайте в `app/api/v1/router.py`.
Префикс `/api/v1` уже назначен. Схемы Pydantic находятся в `app/schemas`, бизнес-логика в `app/services`.
Для защищённых обработчиков используйте `user: CurrentUser` из `app.core.dependencies`,
для синхронной сессии — `db: DbSession` из `app.db.session`. Сервис фиксирует изменения через `db.commit()`.
Модели наследуют `app.db.base.Base`. Для миграции `users` используйте `app.models.user.User`
(BIGSERIAL, уникальные email и username, TIMESTAMPTZ). Импортируйте модели до чтения `Base.metadata` в Alembic.
