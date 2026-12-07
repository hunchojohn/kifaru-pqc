---
applyTo: "src/**/*.py,tests/**/*.py"
---

- Target Python 3.12.
- Use complete type annotations.
- Prefer dataclasses or Pydantic models for domain and external data.
- Use enums for bounded states.
- Separate I/O, domain logic, and HTTP delivery.
- Add docstrings only where the behavior is not obvious.
- Keep modules small and names domain-specific.
- Raise specific exceptions and preserve error context.
- Use UTC for timestamps.
- Never include private key material in models, serialization, or logs.
