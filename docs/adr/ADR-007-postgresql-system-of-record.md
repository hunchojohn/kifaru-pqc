# ADR-007: PostgreSQL as the Production System of Record

## Status

Accepted for future engine persistence.

## Context

The engine requires relational inventory, evidence relationships, migration plans, multi-tenancy, and traceable audit history.

## Decision

Use PostgreSQL with SQLAlchemy and Alembic. Keep Redis out of the mandatory foundation. Do not create database models or migrations until the core domain is approved for implementation.

## Alternatives considered

- Redis as primary storage: rejected.
- SQLite as production storage: rejected due to enterprise concurrency and operational limitations.
- Schema-less document storage: rejected for relational evidence and inventory integrity.

## Consequences

- PostgreSQL becomes an optional implementation dependency only when the domain is implemented.
- Backups, migrations, tenant isolation, and restore testing require operational design.
