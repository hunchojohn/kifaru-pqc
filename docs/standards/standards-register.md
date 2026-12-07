# Standards and Technical Reference Register

This register records authoritative sources used for project design. It is not a compliance statement. Implementation rules require separate evidence and verification.

## NIST FIPS 203

- Official URL: https://csrc.nist.gov/pubs/fips/203/final
- Status: Final; date published 2024-08-13.
- Relevance: ML-KEM key-encapsulation standard.
- Implementation implications: Record ML-KEM-512, ML-KEM-768, and ML-KEM-1024 only after provider support is verified.
- Verification date: 2026-12-07.
- Classification: Final standard.
- Outstanding verification: Review the published errata and potential-updates register before encoding parameter or implementation rules.

## NIST FIPS 204

- Official URL: https://csrc.nist.gov/pubs/fips/204/final
- Status: Final; date published 2024-08-13.
- Relevance: ML-DSA digital-signature standard.
- Implementation implications: Do not infer ML-DSA support from a generic signature name or package presence.
- Verification date: 2026-12-07.
- Classification: Final standard.
- Outstanding verification: Review the published errata and potential-updates register.

## NIST FIPS 205

- Official URL: https://csrc.nist.gov/pubs/fips/205/final
- Status: Final; date published 2024-08-13.
- Relevance: Stateless hash-based signature standard, SLH-DSA.
- Implementation implications: Treat support, signature size, and performance as provider and parameter-set specific.
- Verification date: 2026-12-07.
- Classification: Final standard.

## NIST IR 8547

- Official URL: https://csrc.nist.gov/pubs/ir/8547/final
- Status: Final; date published 2026-10.
- Relevance: Transition planning and identification of quantum-vulnerable and post-quantum standards.
- Implementation implications: Use only the final report for migration guidance. The draft published in 2024 is obsolete and must not be encoded as final requirements.
- Verification date: 2026-12-07.
- Classification: Final interagency report.
- Outstanding verification: Review the final PDF for exact transition terminology and timelines before adding rule mappings.

## NIST SP 800-57

- Official URL: https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final
- Status: Final, Revision 5, Part 1.
- Relevance: Key-management definitions and lifecycle concepts.
- Implementation implications: Inventory key types and lifecycles without claiming compliance.
- Verification date: 2026-12-07.
- Classification: Final recommendation.

## NIST SP 800-131A

- Official URL: https://csrc.nist.gov/pubs/sp/800/131/a/r2/final
- Status: Revision 2 final. Revision 3 may require separate verification.
- Relevance: Transition guidance for cryptographic algorithms and key lengths.
- Implementation implications: Do not encode the planning note or draft as an approved rule.
- Verification date: 2026-12-07.
- Classification: Final recommendation, with current-revision verification pending.

## CycloneDX CBOM

- Official overview: https://cyclonedx.org/capabilities/cbom/
- Official 1.6 JSON reference: https://cyclonedx.org/docs/1.6/json/
- Status: CycloneDX 1.6 includes cryptographic asset support.
- Relevance: Machine-readable cryptographic inventory and interoperability.
- Implementation implications: CBOM support is deferred until export and validation are implemented.
- Verification date: 2026-12-07.
- Classification: Technical specification.
- Selected foundation version: 1.6.
- Validation plan: Pin a verified 1.6 JSON schema and validator; test serial number, BOM version, cryptographic asset, and evidence mapping behavior without private-key fields.

## Open Quantum Safe

- Official project URL: https://openquantumsafe.org/
- Official project repositories: https://github.com/open-quantum-safe
- Status: Supporting open-source project and research ecosystem.
- Relevance: liboqs and optional provider interoperability.
- Implementation implications: Treat releases as external dependencies; pin versions, licences, provider capabilities, and platform support.
- Verification date: 2026-12-07.
- Classification: Supporting project, not a standard.

## OpenSSL provider architecture

- Official documentation: https://github.com/openssl/openssl/blob/master/doc/man7/provider.pod
- Status: Current upstream provider architecture documentation.
- Relevance: Runtime algorithm lookup and provider capability abstraction.
- Implementation implications: Detect capabilities dynamically and record provider version and configuration.
- Verification date: 2026-12-07.
- Classification: Supporting implementation documentation.
- Outstanding verification: Pin to tested OpenSSL releases in each deployment environment.

## IETF hybrid key exchange

- RFC 9954: https://datatracker.ietf.org/doc/rfc9954/
- Status: Published RFC.
- Relevance: Hybrid key exchange in TLS 1.3.
- Implementation implications: Supporting protocol reference for future interoperability testing.
- Verification date: 2026-12-07.
- Classification: Final IETF RFC.

## IETF ML-KEM for TLS 1.3

- Document: https://datatracker.ietf.org/doc/draft-ietf-tls-mlkem/
- Status: Informational draft submitted to IESG for publication; do not treat it as an RFC until the RFC number is verified.
- Relevance: ML-KEM use in TLS 1.3.
- Implementation implications: No implementation rules or compatibility claims until publication status is final.
- Verification date: 2026-12-07.
- Classification: IETF draft, publication pending.

## IETF hybrid ECDHE-MLKEM

- Document: https://datatracker.ietf.org/doc/draft-kwiatkowski-tls-ecdhe-mlkem/
- Status: Internet-Draft, not an IETF endorsement.
- Relevance: Experimental hybrid key-agreement proposal.
- Implementation implications: Research-only reference; do not claim interoperability or standard conformance.
- Verification date: 2026-12-07.
- Classification: Internet-Draft.
