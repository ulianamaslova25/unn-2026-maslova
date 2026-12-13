FROM python:3.14-alpine

# Копируем менеджер пакетов uv из официального образа
COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/uv

WORKDIR /app

# Копируем файлы конфигурации проекта
COPY pyproject.toml uv.lock ./

# Синхронизируем зависимости
RUN uv sync --frozen --no-dev

# Копируем код бота И МИГРАЦИИ
COPY bot/ bot/
COPY migrations/ migrations/

# Настройки для SQLite базы данных и миграций
ENV DATABASE_PATH=/data/database.sqlite
ENV MIGRATIONS_DIR=/app/migrations
VOLUME /data

# Запуск бота в несбуферизованном режиме
CMD ["python", "-u", "-m", "bot"]