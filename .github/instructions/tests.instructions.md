---
applyTo: "tests/**/*.py"
---

- Use focused pytest tests and meaningful names.
- Add Hypothesis properties for variable or generated inputs.
- Test observed, inferred, and unknown outcomes separately.
- Test invalid and boundary inputs.
- Use synthetic fixtures only.
- Never include private-key material.
- Assert public behavior rather than implementation constants.
- Keep tests isolated and deterministic.
