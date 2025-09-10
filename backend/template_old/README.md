# Backend

## DB migrations
- Create a new migration:
```zsh
uv run alembic revision --autogenerate -m "..."
```

- Apply migrations:
```zsh
uv run alembic upgrade head
```
