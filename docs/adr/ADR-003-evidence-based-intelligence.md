# ADR-003: Evidence-Based Cryptographic Intelligence

## Status

Accepted.

## Context

Cryptographic discovery may include direct observations, static inferences, runtime observations, and unknown values. Findings without provenance can create misleading migration plans.

## Decision

Every asset and finding will maintain evidence and provenance, including source, collector, timestamp, confidence, scope, and observation classification. Findings must distinguish observed, inferred, and unknown values.

## Alternatives considered

- Findings-only storage: rejected because evidence cannot be independently reviewed.
- Automatic confidence as a hidden score: rejected because it is not auditable.
- Treating all static detections as observed: rejected because source analysis is frequently inferential.

## Consequences

- Storage and export models become more detailed.
- Findings may be incomplete by design.
- Reports can explain uncertainty instead of presenting assumptions as facts.
