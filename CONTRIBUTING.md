# Contributing to Kifaru PQC

## Development workflow

1. Use an issue or a documented architecture decision to define the work.
2. Create a short-lived branch from `main`.
3. Make a reviewable change and add focused tests.
4. Run all relevant local quality gates.
5. Open a pull request with evidence and compatibility notes.

Use `feature/<issue>-<slug>`, `fix/<issue>-<slug>`, `docs/<slug>`, or `security/<issue>-<slug>` branch names.

## Commit conventions

Use Conventional Commits:

```text
feat(engine): add certificate inventory
fix(api): enforce target scope on TLS scans
docs: document evidence model
test: cover X.509 edge cases
chore: update dependencies
security: remove private-key logging
```

Commits must be small, verifiable, and limited to one coherent concern.

## Development setup

The supported baseline is Python 3.12.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

PowerShell execution policy may prevent activation. Activation is optional; commands can also run by calling `.venv\Scripts\python.exe`.

`uv` is optional and has not been provisioned in this repository. A project-level lock and installer decision will be made when dependency implementation begins.

## Quality requirements

Before opening a pull request, run:

```powershell
ruff check .
ruff format --check .
pyright
pytest
```

Frontend tests and container builds must be added to the applicable workflow only after those components exist.

## Pull request process

- Keep changes within the approved module boundary.
- Explain architectural and security impact.
- Include tests that fail without the change.
- Do not add generated output or fake functionality.
- Document public APIs and configuration.
- Identify standards or licences affected by the change.
- Never include secrets or private key material.

## Architecture restrictions

Do not rewrite boundaries established by architecture decision records. Do not implement cryptographic primitives. Do not bypass provider capability validation. Do not expose private-key material or add compliance claims without a named, validated framework.

## Branch protection

Repository administrators should require:

- Pull request review
- Status checks for Ruff, Pyright, and Pytest
- Conversation resolution
- Linear history
- No force pushes to `main`
- Signed or protected releases where organisation policy requires it
