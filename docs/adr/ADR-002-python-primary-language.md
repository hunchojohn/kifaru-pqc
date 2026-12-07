# ADR-002: Python as the Primary Implementation Language

## Status

Accepted.

## Context

The platform requires cryptographic asset parsing, API services, data analysis, SDK reuse, CLI tooling, and test automation. Python 3.12+ is available and has an established ecosystem for these capabilities.

## Decision

Use Python 3.12+ for the engine, SDK, and CLI. Use FastAPI, Pydantic, SQLAlchemy, Alembic, and Typer in the approved architecture.

## Alternatives considered

- Go: strong operational properties, but weaker fit for the initial SDK and analysis ecosystem.
- Java: mature enterprise support, but would increase the initial implementation footprint.
- Rust: suitable for selected security-critical components, but not as the primary platform in the foundation phase.

## Consequences

- Python package and environment discipline are required.
- Type checking is mandatory despite Python's runtime flexibility.
- Native cryptographic implementations remain prohibited.
