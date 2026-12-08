# API authentication

The Kifaru PQC HTTP API is fail closed.

Set `KIFARU_API_KEY` to a randomly generated secret containing at least 32 characters before startup. The API refuses to start if the value is absent or too short.

Every HTTP request must include:

```text
X-Kifaru-API-Key: <secret>
```

The API compares supplied values using a constant-time comparison.

## Deployment requirements

- Store the API key in a managed secret provider.
- Never place the key in source, URLs, logs, screenshots, or fixtures.
- Rotate the key through deployment configuration.
- Use HTTPS in production.
- Restrict network access to approved clients.
- Configure PostgreSQL for the production system of record.

## HTTP security behavior

The API adds:

- `Cache-Control: no-store`
- `Pragma: no-cache`
- `X-Content-Type-Options: nosniff`
- `X-Frame-Options: DENY`
- `Referrer-Policy: no-referrer`
- HSTS for HTTPS requests

No permissive CORS origin is configured by default.
