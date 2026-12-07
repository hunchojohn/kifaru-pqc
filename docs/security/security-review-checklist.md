# Security review checklist

## Authorization

- [ ] Every network target has explicit authorization.
- [ ] Target scope excludes wildcard, loopback, link-local, metadata, and out-of-scope ranges unless separately approved.
- [ ] Default target policy is deny.

## Data protection

- [ ] No private-key material enters source, logs, databases, fixtures, or exports.
- [ ] Organizational inventory data has tenant and role controls.
- [ ] Evidence is retained according to an approved policy.
- [ ] Export operations require authorization and auditing.

## Cryptography

- [ ] No original cryptographic algorithms are implemented.
- [ ] Provider support is verified at runtime.
- [ ] Standards references identify final, draft, and supporting status.
- [ ] No quantum-proof or compliance claims are made without validation.

## Findings

- [ ] Every finding has source, timestamp, collector, scope, confidence, and evidence.
- [ ] Observed, inferred, and unknown states are distinct.
- [ ] Risk scores include factor explanations and rule versions.

## Dependencies

- [ ] Dependencies are pinned or constrained.
- [ ] Vulnerability and licence checks have run.
- [ ] Optional providers are isolated and documented.
