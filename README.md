# TaskFlow API — КТ6. Финальный проект на Python (FastAPI)

Модульный REST API для управления проектами и задачами:
- **4 функциональных модуля:** `auth`, `users`, `projects`, `tasks` (роутеры, сервисы, Pydantic-схемы).
- **PostgreSQL + SQLAlchemy 2.0 + Alembic:** связи One-to-Many (`User -> Project -> Task`), миграция `alembic/versions/0001_initial.py`.
- **Безопасность:** регистрация с хешированием паролей (`bcrypt`), вход по OAuth2 Password Flow с JWT, ролевой доступ RBAC (`GET /users/`, `PATCH /users/{id}/role` — только `admin`), явный CORS, rate limiting (`5/minute`) на `/auth/login`.
- **Фоновые задачи Celery + Redis:** при создании задачи (`POST /tasks/`) запускается фоновая задача `send_task_created_notification`.
- **Docker Compose:** `docker compose up --build` поднимает `api`, `celery_worker`, `db` (PostgreSQL) и `redis`.
- **CI (GitHub Actions):** `.github/workflows/ci.yml` автоматически запускает `pytest` при каждом `push`.

## Быстрый запуск через Docker Compose

```bash
docker compose up --build
```

После запуска:
- **Swagger UI:** http://localhost:8000/docs
- **Health check:** http://localhost:8000/health

## Локальный запуск тестов

```bash
pip install -r requirements.txt
pytest -v
```

## Деплой на Railway

1. Создайте новый проект на [railway.app](https://railway.app) и подключите GitHub-репозиторий.
2. Добавьте в проект сервисы **PostgreSQL** и **Redis**.
3. В настройках сервиса API укажите переменные окружения:
   - `DATABASE_URL` (из сервиса PostgreSQL, с префиксом `postgresql+psycopg2://`)
   - `REDIS_URL`, `CELERY_BROKER_URL`, `CELERY_RESULT_BACKEND` (из сервиса Redis)
   - `JWT_SECRET_KEY` (любая длинная случайная строка)
   - `CORS_ORIGINS` (ваш домен, например `https://your-frontend.example.com`)
4. Railway автоматически соберёт `Dockerfile`, применит `alembic upgrade head` и запустит `uvicorn` на порту `$PORT`.
