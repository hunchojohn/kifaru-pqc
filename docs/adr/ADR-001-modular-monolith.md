# ADR-001: Modular Monolith Architecture

## Status

Accepted.

## Context

Kifaru PQC spans discovery, inventory, intelligence, API, CLI, and later dashboard capabilities. Introducing distributed services before domain boundaries and operational requirements are proven would add deployment and consistency costs.

## Decision

Implement an initially deployable modular monolith with independent Python modules and explicit interfaces. Keep modules independent enough to extract services later.

## Alternatives considered

- Microservices: rejected for the MVP due to coordination, deployment, and observability overhead.
- Fully monolithic package without module boundaries: rejected because it would make later SDK and engine separation difficult.
- Event-driven architecture as a mandatory baseline: deferred until background processing is justified.

## Consequences

- A small deployment footprint is practical.
- Module boundaries must still be designed and reviewed.
- Cross-module transactions are simpler.
- Redis and distributed worker infrastructure are not mandatory foundations.
