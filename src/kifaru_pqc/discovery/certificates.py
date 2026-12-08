"""Local certificate metadata inspection.

Only public certificates and their public metadata are accepted. Private-key
material must not be passed to this module.
"""

import hashlib
from dataclasses import dataclass
from datetime import UTC
from pathlib import Path
from uuid import UUID

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec, rsa
from cryptography.x509.oid import SignatureAlgorithmOID

from kifaru_pqc.core.models import (
    AssetType,
    CryptographicAsset,
    Evidence,
    EvidenceSourceType,
    ObservationStatus,
)
from kifaru_pqc.discovery.models import DiscoveryResult

COLLECTOR = "kifaru-certificate-discovery"
COLLECTOR_VERSION = "0.1.0"

PRIVATE_KEY_MARKERS = (
    b"-----BEGIN PRIVATE KEY-----",
    b"-----BEGIN ENCRYPTED PRIVATE KEY-----",
    b"-----BEGIN RSA PRIVATE KEY-----",
    b"-----BEGIN EC PRIVATE KEY-----",
    b"-----BEGIN OPENSSH PRIVATE KEY-----",
    b"-----BEGIN PGP PRIVATE KEY BLOCK-----",
)
MAX_CERTIFICATE_BYTES = 10 * 1024 * 1024


@dataclass(frozen=True, slots=True)
class CertificateMetadata:
    subject: str
    issuer: str
    serial_number: str
    not_before: str
    not_after: str
    signature_algorithm: str
    public_key_type: str
    public_key_bits: int | None
    sha256_fingerprint: str


def _contains_private_key(payload: bytes) -> bool:
    upper_payload = payload.upper()
    return any(marker in upper_payload for marker in PRIVATE_KEY_MARKERS)


def _public_key_metadata(public_key: object) -> tuple[str, int | None]:
    if isinstance(public_key, rsa.RSAPublicKey):
        return "RSA", public_key.key_size
    if isinstance(public_key, ec.EllipticCurvePublicKey):
        return "EC", public_key.key_size
    return public_key.__class__.__name__, None


def inspect_certificate(path: Path, project_id: UUID) -> DiscoveryResult:
    if path.stat().st_size > MAX_CERTIFICATE_BYTES:
        raise ValueError("Certificate exceeds the 10 MiB discovery size limit")
    payload = path.read_bytes()
    if _contains_private_key(payload):
        raise ValueError("Private-key material is not accepted")

    certificates: list[x509.Certificate] = []
    if b"-----BEGIN CERTIFICATE-----" in payload:
        for block in payload.split(b"-----END CERTIFICATE-----"):
            if b"-----BEGIN CERTIFICATE-----" not in block:
                continue
            pem = block + b"-----END CERTIFICATE-----"
            certificates.append(x509.load_pem_x509_certificate(pem))
    else:
        certificates.append(x509.load_der_x509_certificate(payload))

    evidence_entries: list[Evidence] = []
    assets: list[CryptographicAsset] = []
    for index, certificate in enumerate(certificates):
        public_key_type, public_key_bits = _public_key_metadata(
            certificate.public_key()
        )
        signature_algorithm = _signature_algorithm(certificate)
        not_before = certificate.not_valid_before_utc.astimezone(UTC).isoformat()
        not_after = certificate.not_valid_after_utc.astimezone(UTC).isoformat()
        fingerprint = certificate.fingerprint(hashes.SHA256()).hex()

        source_ref = str(path)
        if len(certificates) > 1:
            source_ref = f"{source_ref}#certificate-{index + 1}"

        evidence = Evidence(
            source_type=EvidenceSourceType.CERTIFICATE,
            source_ref=source_ref,
            collector=COLLECTOR,
            collector_version=COLLECTOR_VERSION,
            observation_status=ObservationStatus.OBSERVED,
            confidence=1.0,
            payload_sha256=hashlib.sha256(
                certificate.public_bytes(serialization.Encoding.DER)
            ).hexdigest(),
        )
        evidence_entries.append(evidence)

        metadata = CertificateMetadata(
            subject=certificate.subject.rfc4514_string(),
            issuer=certificate.issuer.rfc4514_string(),
            serial_number=str(certificate.serial_number),
            not_before=not_before,
            not_after=not_after,
            signature_algorithm=signature_algorithm,
            public_key_type=public_key_type,
            public_key_bits=public_key_bits,
            sha256_fingerprint=fingerprint,
        )
        asset_name = f"x509:{metadata.sha256_fingerprint}"
        assets.append(
            CryptographicAsset(
                project_id=project_id,
                asset_type=AssetType.CERTIFICATE,
                name=asset_name,
                observation_status=ObservationStatus.OBSERVED,
                evidence_ids=(evidence.evidence_id,),
            )
        )

    return DiscoveryResult(tuple(assets), tuple(evidence_entries))


def _signature_algorithm(certificate: x509.Certificate) -> str:
    oid = certificate.signature_algorithm_oid
    if oid == SignatureAlgorithmOID.RSA_WITH_SHA256:
        return "sha256WithRSAEncryption"
    if oid == SignatureAlgorithmOID.RSA_WITH_SHA384:
        return "sha384WithRSAEncryption"
    if oid == SignatureAlgorithmOID.RSA_WITH_SHA512:
        return "sha512WithRSAEncryption"
    if oid == SignatureAlgorithmOID.ECDSA_WITH_SHA256:
        return "ecdsa-with-SHA256"
    if oid == SignatureAlgorithmOID.ECDSA_WITH_SHA384:
        return "ecdsa-with-SHA384"
    if oid == SignatureAlgorithmOID.ECDSA_WITH_SHA512:
        return "ecdsa-with-SHA512"
    return oid.dotted_string
