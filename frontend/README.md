# Штурвал · React + TypeScript

Запустите FastAPI с миграциями по инструкции в `../backend/README.md`. Проверьте, что `/docs` содержит `/api/v1/posts` и `/api/v1/users/search`.

Из `frontend` с Node.js 22.12+:

```sh
npm ci
npm run dev
```

Откройте `http://localhost:5173`. По умолчанию запросы идут на `http://localhost:8000/api/v1`. Для другого адреса скопируйте `.env.example` в `.env` и задайте `VITE_API_URL`. Адрес интерфейса должен быть в `CORS_ORIGINS` сервера. Проверка TypeScript и сборка: `npm run build`.

Лента, комментарии, поиск и профили доступны гостям. Для публикаций, лайков и подписок зарегистрируйтесь. Токен хранится в sessionStorage текущей вкладки. При выходе очищается и кеш запросов.
