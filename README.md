# Kifaru PQC

Kifaru PQC is the working name for a Post-Quantum Cryptography Intelligence and Migration Platform. The project aims to help organisations and developers discover cryptographic assets, assess migration exposure, understand cryptographic dependencies, and integrate evidence-backed intelligence into existing security systems.

## Development status

This repository is in its foundation phase. It currently provides packaging metadata, contribution and security governance, architecture records, documentation structure, and initial CI configuration. It does not yet implement cryptographic discovery, a scanner, a database, an API, a dashboard, or a risk engine.

## Planned product components

- **Kifaru Engine:** modular cryptographic discovery and intelligence engine.
- **Kifaru SDK:** reusable Python models and API integration support.
- **Kifaru Command Centre:** enterprise web interface built on the engine API.

## Architecture

The first implementation will use a modular monolith. FastAPI will expose the engine API; Pydantic will validate domain and API models; SQLAlchemy and Alembic will support PostgreSQL persistence. Typer will provide CLI integration later. React, TypeScript, Vite, and Tailwind CSS are reserved for the separately deployable command-centre phase.

The initial core domain defines organisations, projects, cryptographic assets, evidence, findings, provider capabilities, and scans. It deliberately does not contain private-key fields or scanner behavior.

The inventory API persists through SQLAlchemy. PostgreSQL is the production target and requires `psycopg`; SQLite is supported for local tests and does not replace PostgreSQL in production.

Source and manifest discovery is available as a pure, read-only module for package manifests and common source files. It does not perform network scanning and does not classify risk.

Certificate discovery parses local PEM or DER public certificates and records public metadata and evidence. Private-key material is rejected.

## Installation status

Kifaru PQC requires Python 3.12 or newer. Docker is recommended for PostgreSQL and complete development environments. OpenSSL remains an integration dependency and will be supported only after provider capability verification.

This repository uses `pyproject.toml` and locked development dependencies for reproducible installation. A virtual environment is recommended for local development.

## Security notice

Kifaru PQC will not implement original cryptographic algorithms or claim that a system is quantum-proof. Private-key material must not be collected, persisted, logged, or exposed. All findings require evidence and provenance, and network targets must be explicitly authorised.

See [SECURITY.md](SECURITY.md) before reporting or testing vulnerabilities.

## Development

See [CONTRIBUTING.md](CONTRIBUTING.md) for workflow and quality requirements.

## Documentation

- [Architecture records](docs/adr/)
- [Architecture overview](docs/architecture/)
- [Development documentation](docs/development/)
- [Security documentation](docs/security/)
- [Standards register](docs/standards/standards-register.md)
- [Roadmap](ROADMAP.md)

## Licence

Kifaru PQC is licensed under the Apache License 2.0. Third-party licence compatibility will be reviewed before each dependency or integration is approved.
