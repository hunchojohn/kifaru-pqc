---
description: Add focused tests for an approved behavior
---

Add only tests that prove the requested behavior. Use pytest and Hypothesis where appropriate.

Cover:

- The normal case
- Boundary and invalid cases
- Observed, inferred, unknown, and unsupported outcomes where applicable
- Private-key rejection
- Authorisation scope
- Public API contracts

Do not use meaningless coverage tests or synthetic private-key material.
