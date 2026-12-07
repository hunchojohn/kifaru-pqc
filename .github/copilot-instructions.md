# Copilot instructions for Kifaru PQC

## Scope

- Work incrementally and preserve the modular-monolith architecture.
- Implement only the work in the current approved phase.
- Do not create application, scanning, risk, database, dashboard, or cryptographic implementations without explicit approval.
- Read architecture records in `docs/adr/` before architectural changes.

## Architectural boundaries

- `kifaru_pqc.core` owns domain models and invariants.
- Discovery modules collect evidence; they do not silently assign compliance or risk status.
- Intelligence modules interpret evidence and standards references.
- Risk modules produce explainable factors, not opaque scores.
- API modules deliver application behavior and must not contain scanner logic.
- CLI modules delegate to SDK or engine interfaces.
- Command-centre logic must remain in the frontend and must not duplicate engine decisions.

## Python standards

- Use Python 3.12+ syntax and standard project conventions.
- Prefer small, typed, pure functions.
- Use Pydantic v2 for external and configuration models.
- Use explicit return types and parameter types.
- Keep public APIs documented.
- Use dependency injection rather than service globals.
- Do not use `from ... import *`.
- Do not use broad exception handlers or fake success fallbacks.

## Type and quality requirements

- Pyright strict mode is the baseline.
- Ruff must pass before tests.
- Add focused pytest tests and Hypothesis properties where behavior is variable.
- Test failures must demonstrate missing behavior; do not add constant or implementation-only tests.

## Secure coding

- Never implement original cryptographic algorithms.
- Never claim that a system is quantum-proof.
- Never accept, log, persist, or export private-key material.
- Never perform network scanning without an explicitly authorised target and scope.
- Separate observed, inferred, and unknown values.
- Every finding requires evidence and provenance.
- Risk explanations must include factors and rule versions.
- Verify provider capabilities at runtime; do not hardcode support assumptions.
- Avoid compliance claims without a named framework, version, and validated mapping.
- Keep secrets out of source, logs, fixtures, tests, and examples.

## Dependencies

- Prefer the Python standard library and reviewed dependencies.
- Keep runtime dependencies small.
- Do not add PostgreSQL drivers, Redis, Docker providers, liboqs, or OpenSSL bindings unless an approved implementation requires them.
- Record licence implications for integrations.
- Do not add dependencies to satisfy a trivial helper.

## Documentation

- Update relevant architecture and standards documents for public behavior.
- Document configuration and failure behavior.
- Do not invent publication dates, standard requirements, or benchmark results.
- Mark draft and final standards distinctly.

## Review discipline

- Make one reviewable change at a time.
- Inspect the diff before completion.
- Do not regenerate or rewrite unrelated files.
- Stop and ask for approval before architectural rewrites or a new implementation phase.
