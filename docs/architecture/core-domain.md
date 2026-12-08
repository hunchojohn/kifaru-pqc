# Core domain

The core domain is a typed, implementation-neutral model for cryptographic inventory.

## Entities

- Organisation
- Project
- Cryptographic asset
- Evidence
- Finding
- Finding factor
- Provider capability
- Scan

## Observation states

Every asset and finding can be:

- `observed`: directly supported by evidence
- `inferred`: derived from another fact
- `unknown`: not established

These states are not confidence values. Confidence is independently represented from zero to one.

## Evidence

Evidence records describe:

- Source type and source reference
- Collector and collector version
- Collection time
- Observation state
- Confidence
- SHA-256 payload hash

Evidence payload content is not stored in the core model. This prevents private-key material and large raw payloads from becoming implicit domain fields.

## Provider capabilities

Provider capability records include provider name, version, supported algorithm names, observation time, and evidence reference. Algorithm support must be verified by runtime evidence.

## Findings

Findings remain rule-based and explainable. A finding carries a rule identifier and version plus factor-level explanations that reference evidence.

## Phase boundary

The core domain is available without database, API, scanner, or migration-engine implementations. Persistence, discovery, and network access remain later approved phases.
