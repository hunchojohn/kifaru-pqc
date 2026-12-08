"""Read-only source-file discovery."""

import hashlib
import re
from pathlib import Path
from uuid import UUID

from kifaru_pqc.core.models import (
    AssetType,
    CryptographicAsset,
    Evidence,
    EvidenceSourceType,
    ObservationStatus,
)
from kifaru_pqc.discovery.models import DiscoveryResult

COLLECTOR = "kifaru-source-discovery"
COLLECTOR_VERSION = "0.1.0"
MAX_SOURCE_BYTES = 10 * 1024 * 1024

CRYPTO_LIBRARY_PATTERNS: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"\bcryptography\b", re.IGNORECASE), "cryptography"),
    (re.compile(r"\bpyca\b", re.IGNORECASE), "pyca"),
    (re.compile(r"\bOpenSSL\b", re.IGNORECASE), "OpenSSL"),
    (re.compile(r"\bnode:crypto\b", re.IGNORECASE), "node:crypto"),
    (re.compile(r"\bcrypto\b", re.IGNORECASE), "crypto"),
)

ALGORITHM_PATTERNS: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"\bRSA(?:-\d+)?\b", re.IGNORECASE), "RSA"),
    (re.compile(r"\bECDSA\b", re.IGNORECASE), "ECDSA"),
    (re.compile(r"\bECDH\b", re.IGNORECASE), "ECDH"),
    (re.compile(r"\bAES(?:-\d+)?\b", re.IGNORECASE), "AES"),
    (re.compile(r"\bSHA(?:-)?(?:1|224|256|384|512)\b", re.IGNORECASE), "SHA"),
    (re.compile(r"\bEd25519\b", re.IGNORECASE), "Ed25519"),
    (re.compile(r"\bML-KEM(?:-\d+)?\b", re.IGNORECASE), "ML-KEM"),
    (re.compile(r"\bML-DSA(?:-\d+)?\b", re.IGNORECASE), "ML-DSA"),
    (re.compile(r"\bSLH-DSA\b", re.IGNORECASE), "SLH-DSA"),
)


def discover_source_file(path: Path, project_id: UUID) -> DiscoveryResult:
    if path.stat().st_size > MAX_SOURCE_BYTES:
        raise ValueError("Source file exceeds the 10 MiB discovery size limit")
    payload = path.read_bytes()
    text = payload.decode("utf-8", errors="replace")
    evidence = Evidence(
        source_type=EvidenceSourceType.SOURCE_CODE,
        source_ref=str(path),
        collector=COLLECTOR,
        collector_version=COLLECTOR_VERSION,
        observation_status=ObservationStatus.INFERRED,
        confidence=0.80,
        payload_sha256=hashlib.sha256(payload).hexdigest(),
    )

    detected_names: set[tuple[AssetType, str]] = set()
    for pattern, name in CRYPTO_LIBRARY_PATTERNS:
        if pattern.search(text):
            detected_names.add((AssetType.LIBRARY, name))
    for pattern, name in ALGORITHM_PATTERNS:
        if pattern.search(text):
            detected_names.add((AssetType.ALGORITHM, name))

    assets = tuple(
        CryptographicAsset(
            project_id=project_id,
            asset_type=asset_type,
            name=name,
            observation_status=ObservationStatus.INFERRED,
            evidence_ids=(evidence.evidence_id,),
        )
        for asset_type, name in sorted(
            detected_names, key=lambda item: (item[0], item[1])
        )
    )
    return DiscoveryResult(assets, (evidence,))
