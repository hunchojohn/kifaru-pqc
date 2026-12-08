# Architecture overview

Kifaru PQC is planned as a modular monolith. Modules share one typed domain model and data store, while exposing stable boundaries for discovery, intelligence, integration, API, and SDK consumers.

The implementation is not present in the foundation release. This document describes intended boundaries only.

## Component relationships

```text
Source and runtime collectors
        |
        v
Discovery modules -> evidence -> inventory
                             |
                             v
                       risk and graph
                             |
                             v
         REST API -> SDK / CLI / Command Centre
                             |
                             v
                       CBOM and exports
```

## Module boundaries

- `core`: shared domain and application invariants.
- `discovery`: asset collection and evidence creation.
- `detectors`: classification helpers.
- `intelligence`: standards-aware interpretation.
- `risk`: explainable assessment.
- `graph`: cryptographic dependency relationships.
- `cbom`: export and validation.
- `crypto_agility`: future migration abstractions.
- `benchmarking`: controlled provider and algorithm benchmarks.
- `integrations`: external system adapters.
- `api`: HTTP delivery.
- `cli`: local command interface.

Future modules must not be exposed as working implementations until they contain tested behavior.

## Discovery boundary

The discovery module collects evidence and creates candidate cryptographic assets. It does not assign quantum risk, compliance status, or migration status. Source detections are inferred; package-manifest detections are observed from the declared dependency evidence.

Certificate discovery accepts public PEM or DER certificates only. Private-key payloads are rejected; certificate records contain public subject, issuer, validity, signature, public-key, and fingerprint metadata.

Configured TLS inspection accepts a named target and authorization reference. Public DNS resolution is verified before connection; private, loopback, link-local, and multicast targets require explicit private-network authorization. No private-key material is accepted or persisted.
