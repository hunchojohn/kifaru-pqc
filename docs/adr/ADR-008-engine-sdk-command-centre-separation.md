# ADR-008: Separation of Engine, SDK and Command Centre

## Status

Accepted.

## Context

The engine, developer SDK, CLI, and web interface have different deployment lifecycles and dependency requirements.

## Decision

Keep the engine as the authoritative inventory service. Keep the SDK dependency-light and reusable. Keep the Command Centre as a client of the REST API. Do not duplicate risk or inventory logic in the frontend.

## Alternatives considered

- Dashboard connecting directly to PostgreSQL: rejected.
- SDK owning server state: rejected.
- Monolithic CLI embedding an independent inventory database: rejected.

## Consequences

- Versioned API contracts are necessary.
- SDK compatibility becomes independently testable.
- Frontend implementation can remain delivery-oriented.
