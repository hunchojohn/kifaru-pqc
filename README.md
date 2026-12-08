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

## Installation status

The runtime is currently Python 3.12+. No supported Docker or OpenSSL executable was available during repository foundation. Docker and OpenSSL integrations must be verified before they are documented as requirements or used by implementation code.

This repository uses `pyproject.toml` for packaging. Dependency installation and lock strategy will be established with a single reproducible tool before application implementation. `uv` was not available in the verified environment; installing it is optional and should be done as a project-tool decision rather than as a system package.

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
