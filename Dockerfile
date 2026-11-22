FROM python:3.14-alpine

COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/uv

WORKDIR /app

COPY pyproject.toml uv.lock ./

RUN uv sync --frozen --no-dev

COPY bot/ bot/

CMD ["python", "-u", "-m", "bot"]