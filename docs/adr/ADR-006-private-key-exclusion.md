# ADR-006: Private-Key Exclusion and Sensitive Data Handling

## Status

Accepted.

## Context

Cryptographic inventories can expose sensitive organisational details. Private-key material must never become a normal inventory or fixture.

## Decision

Reject private-key material from scans, API requests, files, logs, and fixtures. Store public identifiers and metadata only. Encrypt organisational inventory data and apply tenant and role controls.

## Alternatives considered

- Store private keys for migration assistance: rejected.
- Accept private keys as opaque blobs: rejected.
- Rely only on operational secret handling: rejected because private-key fields should not exist.

## Consequences

- Certificate parsing must distinguish public and private inputs.
- Test fixtures must use synthetic public data or invalid placeholders.
- A separate, out-of-scope key-management system is required for actual keys.
