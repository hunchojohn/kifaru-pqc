from datetime import UTC, datetime, timedelta
from pathlib import Path
from uuid import UUID

import pytest
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.x509.oid import NameOID

from kifaru_pqc.core.models import AssetType, ObservationStatus
from kifaru_pqc.discovery.certificates import inspect_certificate


def create_certificate_payload(path: Path) -> bytes:
    private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    subject = issuer = x509.Name(
        [x509.NameAttribute(NameOID.COMMON_NAME, "Kifaru Test Certificate")]
    )
    now = datetime.now(UTC)
    certificate = (
        x509.CertificateBuilder()
        .subject_name(subject)
        .issuer_name(issuer)
        .public_key(private_key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(now - timedelta(days=1))
        .not_valid_after(now + timedelta(days=30))
        .sign(private_key, hashes.SHA256())
    )
    payload = certificate.public_bytes(serialization.Encoding.PEM)
    path.write_bytes(payload)
    return payload


def test_inspect_public_certificate(tmp_path: Path) -> None:
    certificate_path = tmp_path / "certificate.pem"
    create_certificate_payload(certificate_path)

    result = inspect_certificate(certificate_path, UUID(int=10))

    assert len(result.assets) == 1
    assert result.assets[0].asset_type == AssetType.CERTIFICATE
    assert result.assets[0].observation_status == ObservationStatus.OBSERVED
    assert result.assets[0].name.startswith("x509:")
    assert len(result.evidence) == 1
    assert len(result.evidence[0].payload_sha256) == 64


def test_inspect_der_certificate(tmp_path: Path) -> None:
    certificate_path = tmp_path / "certificate.pem"
    create_certificate_payload(certificate_path)
    certificate = x509.load_pem_x509_certificate(certificate_path.read_bytes())
    der_path = tmp_path / "certificate.der"
    der_path.write_bytes(certificate.public_bytes(serialization.Encoding.DER))

    result = inspect_certificate(der_path, UUID(int=11))

    assert len(result.assets) == 1
    assert result.assets[0].asset_type == AssetType.CERTIFICATE


def test_private_key_input_is_rejected(tmp_path: Path) -> None:
    certificate_path = tmp_path / "private.pem"
    certificate_path.write_bytes(b"-----BEGIN PRIVATE KEY-----\nsynthetic\n")

    with pytest.raises(ValueError, match="Private-key material"):
        inspect_certificate(certificate_path, UUID(int=12))


def test_invalid_certificate_is_rejected(tmp_path: Path) -> None:
    certificate_path = tmp_path / "invalid.pem"
    certificate_path.write_bytes(b"-----BEGIN CERTIFICATE-----\ninvalid\n")

    with pytest.raises(ValueError):
        inspect_certificate(certificate_path, UUID(int=13))
