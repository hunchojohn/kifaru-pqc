# Database and migrations

PostgreSQL is the production system of record. Set `KIFARU_DATABASE_URL` to a PostgreSQL URL before starting the API or running production migrations.

SQLite is supported for local tests and test-only API runs. It is not a production replacement for PostgreSQL.

## Migration commands

Apply migrations:

```powershell
$env:KIFARU_DATABASE_URL = "postgresql+psycopg://..."
alembic upgrade head
```

Create a migration after an approved model change:

```powershell
alembic revision --autogenerate -m "describe change"
```

Review every generated migration. Do not include private-key fields, real data, or unapproved destructive changes.

## Persistence boundaries

- SQLAlchemy models mirror the core domain.
- Foreign keys preserve organisation, project, asset, and evidence relationships.
- Evidence stores source metadata and a payload hash, not evidence payload contents or private-key material.
- The API validates URL and body project identity before persistence.
