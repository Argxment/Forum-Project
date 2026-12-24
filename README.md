# Штурвал

[Открыть сайт](https://cinnamurra.ru) · [Документация API](https://cinnamurra.ru/docs)

«Штурвал» — социальная сеть с общей лентой. Читать посты, комментарии и профили можно без регистрации. После входа можно публиковать записи, ставить лайки, комментировать и подписываться на других пользователей.

К записи можно прикрепить до четырёх файлов общим размером до 50 МБ: изображения JPEG, PNG, WebP и видео MP4, WebM. Видео воспроизводится прямо в ленте.

## Как запустить локально

Понадобятся Git и Docker с Compose v2. Скачайте проект:

```sh
git clone https://github.com/Argxment/Forum-Project.git
cd Forum-Project
```

Скопируйте `.env.example` в `.env` в корне проекта. Задайте два разных случайных значения: `POSTGRES_PASSWORD` для PostgreSQL и `SECRET_KEY` для подписи токенов. Для каждого подойдёт строка из 64 шестнадцатеричных символов. Если установлен OpenSSL, выполните `openssl rand -hex 32` отдельно для каждого значения.

Запустите приложение:

```sh
docker compose up -d --build --wait
```

Откройте [Штурвал](http://localhost:8081) или [Swagger](http://localhost:8081/docs). Для остановки выполните `docker compose stop`, для повторного запуска — `docker compose start`.

## Как это работает

Nginx отдаёт интерфейс на React и TypeScript и передаёт запросы `/api/v1` в FastAPI. При запуске Alembic применяет миграции PostgreSQL. База и вложения хранятся в отдельных томах Docker. Команда `docker compose down -v` удалит оба тома вместе с данными.

[Интерфейс](frontend/README.md) · [Сервер](backend/README.md) · [Схема базы данных](backend/DATABASE.md)
