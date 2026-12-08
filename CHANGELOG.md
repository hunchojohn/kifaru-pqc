# Changelog

All notable changes to this project will be documented in this file.

## [Unreleased]

### Added

- Typed core domain models for organisations, projects, assets, evidence, findings, provider capabilities, and scans.
- Observation-state separation for observed, inferred, and unknown values.
- Evidence SHA-256 payload validation without storing evidence payload contents.
- Focused core-domain tests.
- SQLAlchemy and Alembic persistence models.
- Initial core inventory Alembic migration.
- Minimal organisation, project, and cryptographic asset REST endpoints.
- API and migration integration tests using SQLite.
- Read-only source and package-manifest discovery for Python and JavaScript projects.
- Discovery evidence and inferred asset tests.
- Local PEM and DER certificate metadata discovery.
- Rejection of private-key-bearing certificate inputs.
- Certificate discovery tests for RSA, DER, and invalid inputs.
- Configured TLS handshake discovery with explicit authorization.
- Private-network and wildcard target safeguards.
- Fail-closed API-key authentication and security response headers.
- Typer CLI for directory, certificate, TLS, and database operations.
- Discovery size limits and directory symlink exclusions.

## [0.1.0] - 2026-12-07

### Added

- Initial repository governance
- Python 3.12 package metadata
- Apache License 2.0
- Architecture and standards documentation structure
- Initial pytest package-import and metadata checks
- GitHub Actions foundation workflow
- Issue and pull request templates
- Security and contribution policies

This foundation does not include an implemented application, scanner, database model, API, or dashboard.
