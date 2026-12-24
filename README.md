# Штурвал

Социальная сеть на React, FastAPI и PostgreSQL 17. Для запуска нужны Docker и Compose v2. Из корня на Linux выполните один раз:

```sh
umask 077
test -e .env || sed -e "s/^POSTGRES_PASSWORD=$/POSTGRES_PASSWORD=$(openssl rand -hex 32)/" -e "s/^SECRET_KEY=$/SECRET_KEY=$(openssl rand -hex 48)/" .env.example > .env
```

На Windows скопируйте `.env.example` в `.env` и заполните оба значения разными случайными строками (например, два вызова `python -c "import secrets; print(secrets.token_hex(48))"`). Для пароля БД используйте символы hex, так как он входит в URL. Для сервера установите `APP_ENV=production` и `PUBLIC_ORIGIN` с HTTPS без завершающего слеша. Не перезаписывайте `.env` при обновлении.

```sh
docker compose up -d --build --wait
docker compose ps
curl -fsS http://127.0.0.1:8081/api/v1/posts
```

Откройте [сайт](http://localhost:8081) или [Swagger](http://localhost:8081/docs). Проверьте регистрацию, создание поста и комментария. Гости могут читать ленту. Для разработки без Docker см. [backend](backend/README.md), [схему БД](backend/DATABASE.md) и [frontend](frontend/README.md).

Публичный HTTPS-прокси должен направлять все пути на `http://127.0.0.1:8081`, передавая Host и X-Forwarded-Proto. Внутренний Nginx обслуживает React и передаёт API в backend. PostgreSQL хранит данные в томе `krug_pgdata`. После готовности БД backend применяет Alembic до запуска Uvicorn.

Перед обновлением сохраните резервную копию вне репозитория: `docker compose exec -T db pg_dump -U krug -Fc krug > ../krug.dump`. Повторите команду запуска. Диагностика: `docker compose logs --tail=80`. Для остановки используйте `docker compose stop`, для запуска — `docker compose start`. Не используйте `down -v`: он удалит данные.

Вложения хранятся в томе `krug_media`. Сохраняйте его вместе с дампом БД. На внешнем Nginx установите `client_max_body_size 52m;` для сайта: 50 МБ на файлы плюс поля формы. Поддерживаются JPEG, PNG, WebP, MP4 и WebM без перекодирования.
