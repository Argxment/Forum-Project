# PostgreSQL 16+ и Alembic

Из `backend` установите зависимости и настройте `SECRET_KEY` по [README](README.md).
Для локального PostgreSQL с доступными `createuser` и `createdb` создайте роль и базу один раз:

```powershell
createuser -U postgres -P forum_app
createdb -U postgres -O forum_app -E UTF8 social_network
```

В `.env` задайте `DATABASE_URL=postgresql+psycopg://forum_app:PASSWORD@localhost:5432/social_network`, заменив PASSWORD на URL-кодированный пароль роли. FastAPI и Alembic используют одну настройку.

```powershell
.venv\Scripts\python -m alembic upgrade head
.venv\Scripts\python -m alembic current
.venv\Scripts\python -m alembic check
```

Для демонстрации в `development` установите переменную процесса `DEMO_PASSWORD` (8–128 символов) и выполните `.venv\Scripts\python -m app.db.seed`. Вход: `demo_alice` или `demo_bob`. Создаётся по одной записи каждого типа взаимодействия. Если имя занято, загрузка пропускается.

Новые модели экспортируйте в `app/models/__init__.py`. После изменения моделей выполните `python -m alembic revision --autogenerate -m "description"` в активном окружении и проверьте обе функции миграции. На пустой тестовой БД проверьте `upgrade head`, `downgrade base`, затем снова `upgrade head`. Откат до base удаляет таблицы проекта с данными.

```mermaid
erDiagram
    users ||--o{ posts : writes
    users ||--o{ comments : writes
    posts ||--o{ comments : contains
    comments o|--o{ comments : parent
    users ||--o{ likes : gives
    posts ||--o{ likes : receives
    users ||--o{ follows : follower
    users ||--o{ follows : following
    users {
        bigint id PK
        varchar username UK
        varchar email UK
        text password_hash
        varchar display_name
        varchar bio
        text avatar_url
        timestamptz created_at
        timestamptz updated_at
    }
    posts {
        bigint id PK
        bigint author_id FK
        text content
        timestamptz created_at
        timestamptz updated_at
    }
    comments {
        bigint id PK
        bigint author_id FK
        bigint post_id FK
        bigint parent_id FK
        text content
        timestamptz created_at
        timestamptz updated_at
    }
    likes {
        bigint id PK
        bigint user_id FK
        bigint post_id FK
        timestamptz created_at
    }
    follows {
        bigint id PK
        bigint follower_id FK
        bigint following_id FK
        timestamptz created_at
    }
```

Пары `(post_id, user_id)` и `(follower_id, following_id)` уникальны. Самоподписка запрещена. Удаление пользователя или поста каскадное; для удалённого родительского комментария `parent_id` обнуляется. Индексы по времени и ID поддерживают стабильную сортировку общей ленты, постов автора и комментариев. Обратный индекс подписок ускоряет выборку подписчиков.
