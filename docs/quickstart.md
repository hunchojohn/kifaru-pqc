# Quick start

## Requirements

- Python 3.12 or newer
- PostgreSQL for production deployments
- Docker for the recommended containerised development workflow

## Install

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install --upgrade pip
.venv\Scripts\python.exe -m pip install -e ".[dev]"
```

## Configure API authentication

Generate a random secret containing at least 32 characters:

```powershell
$env:KIFARU_API_KEY = "<random-secret-at-least-32-characters>"
$env:KIFARU_DATABASE_URL = "sqlite:///./kifaru.db"
```

The API refuses to start without a sufficiently strong key.

## Run migrations and the API

```powershell
kifaru-pqc db-upgrade
uvicorn kifaru_pqc.api.app:app --host 127.0.0.1 --port 8000
```

Send authenticated API requests with:

```text
X-Kifaru-API-Key: <same-random-secret>
```

## Run discovery locally

```powershell
kifaru-pqc inspect-directory . --project-id <uuid>
kifaru-pqc inspect-certificate certificate.pem --project-id <uuid>
kifaru-pqc inspect-tls example.com --project-id <uuid> --authorization-reference change-ticket/TLS-001
```

TLS inspection is not an arbitrary scanner. The target and authorization reference must be known and approved.
