# ADR-004: Cryptographic Provider Abstraction

## Status

Accepted.

## Context

Available cryptographic algorithms depend on provider, library, build, configuration, operating system, and runtime version. Listings alone cannot establish implementation support.

## Decision

Represent provider capabilities as runtime-observed records and route provider-specific operations through abstractions. Do not infer support solely from an algorithm name or a library manifest.

## Alternatives considered

- Hardcoded provider matrix: rejected because it becomes stale and may be false.
- Direct OpenSSL or liboqs calls throughout application code: rejected because it creates non-replaceable coupling.
- Hiding provider limitations: rejected because it undermines interoperability claims.

## Consequences

- Capability verification is required.
- Provider adapters remain optional and versioned.
- Runtime provider state becomes part of provenance.
