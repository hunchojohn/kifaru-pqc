# Development dependency management

The project is Python 3.12 and uses `pyproject.toml` as the package metadata source.

## Current status

`uv` was not available during repository foundation. It is not declared as an installed system dependency. The baseline development setup is pip and a virtual environment.

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install --upgrade pip
.venv\Scripts\python.exe -m pip install -e ".[dev]"
```

Before application implementation, the project should select one reproducible dependency workflow:

- uv with a committed lockfile, or
- pip-tools with compiled requirements and hashes, or
- pip with a documented constraints and lock process.

PostgreSQL drivers, Redis clients, Docker, OpenSSL, liboqs, and frontend dependencies must not be added without an implemented requirement.
