---
applyTo: "**/*.{py,md,yaml,yml,json,toml,ts,tsx}"
---

- Apply least privilege and tenant isolation.
- Require explicit authorised targets for network operations.
- Deny broad network scope unless independently approved.
- Keep evidence and provenance.
- Use reviewed cryptographic libraries only.
- Never implement cryptographic primitives.
- Do not generate or include real private keys.
- Do not expose secret values in diagnostics or exports.
- Use secure defaults and document any security-sensitive configuration.
- Review standards references against authoritative sources.
