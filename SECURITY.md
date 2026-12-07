# Security Policy

## Supported releases

Kifaru PQC has not reached a stable release. The `main` branch is the only support baseline until release support is formally documented.

## Reporting a vulnerability

Do not open a public issue for a suspected vulnerability.

Use the private vulnerability-reporting mechanism configured by the repository owner. A private reporting mechanism and a security contact have not yet been configured.

Owner action required:

- Configure GitHub private vulnerability reporting or an equivalent secure channel.
- Replace repository placeholders with a monitored security contact.
- Document response targets and supported release expectations.

The repository intentionally contains no fabricated security email address or URL.

## Sensitive report handling

Reports may contain:

- Proof of concept
- System details
- Access paths
- Cryptographic inventory data
- Target organisation information

Do not attach sensitive material to public issues. Minimise evidence and redact secrets or organisational identifiers.

## Security review checklist

- No private-key material is accepted or stored.
- Network targets are explicitly authorised.
- Tenant boundaries are enforced.
- Evidence and provenance accompany findings.
- Risk factors are explainable.
- Algorithm support is verified against provider capabilities.
- No claim is presented as quantum-proof or compliance-certified.
- Dependencies are pinned and reviewed.
- Third-party licences are recorded.
- Secrets are absent from source, logs, fixtures, and test output.
