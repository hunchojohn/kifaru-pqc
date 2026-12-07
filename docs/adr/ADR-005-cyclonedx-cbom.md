# ADR-005: CycloneDX CBOM Interoperability

## Status

Accepted; schema selection pending official verification.

## Context

CycloneDX supports machine-readable cryptographic-bill-of-materials content. Implementation versions and cryptographic asset mappings must be validated before migration rules rely on them.

## Decision

Generate and validate CycloneDX CBOM documents only with a pinned, verified schema version. Preserve source evidence outside or alongside the CBOM according to schema support.

## Alternatives considered

- Proprietary JSON inventory format: rejected for exchange interoperability.
- Unvalidated export: rejected because schema-invalid output is misleading.
- Hardcoding the latest schema: rejected until its exact status and tooling are verified.

## Consequences

- The foundation does not claim CBOM support.
- Schema version and validator tooling must be recorded.
- A schema update requires compatibility testing.
