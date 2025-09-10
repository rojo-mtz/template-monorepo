# apps/backend/Dockerfile
FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PATH="/app/.venv/bin:$PATH" \
    PYTHONPATH="/app" \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy

WORKDIR /app

# Install uv
COPY --from=ghcr.io/astral-sh/uv:0.5.11 /uv /uvx /bin/

# Copy manifests first for build cache
COPY pyproject.toml uv.lock ./
# If you don't have uv.lock, generate it:
# RUN uv lock
RUN uv sync --frozen --no-install-project

# App files
COPY alembic.ini ./
COPY app ./app

# Install the project (scripts/entry points available via uv)
RUN uv sync

EXPOSE 8000
CMD ["sh", "-c", "uv run uvicorn app.main:app --host 0.0.0.0 --port ${PORT}"]
