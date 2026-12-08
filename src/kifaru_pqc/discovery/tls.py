"""Configured, read-only TLS endpoint inspection."""

import hashlib
import ipaddress
import socket
import ssl
from dataclasses import dataclass
from uuid import UUID

from cryptography import x509
from cryptography.hazmat.primitives import hashes
from pydantic import BaseModel, ConfigDict, Field, model_validator

from kifaru_pqc.core.models import (
    AssetType,
    CryptographicAsset,
    Evidence,
    EvidenceSourceType,
    ObservationStatus,
)
from kifaru_pqc.discovery.models import DiscoveryResult

COLLECTOR = "kifaru-tls-discovery"
COLLECTOR_VERSION = "0.1.0"


class ConfiguredTLSTarget(BaseModel):
    model_config = ConfigDict(extra="forbid")

    host: str = Field(min_length=1, max_length=253)
    port: int = Field(default=443, ge=1, le=65535)
    server_name: str | None = Field(default=None, max_length=253)
    timeout_seconds: float = Field(default=5.0, gt=0.0, le=60.0)
    authorization_reference: str = Field(min_length=1, max_length=500)
    allow_private_network: bool = False

    @model_validator(mode="after")
    def validate_host(self) -> "ConfiguredTLSTarget":
        host = self.host.strip()
        if host != self.host:
            raise ValueError("host must not contain surrounding whitespace")
        if any(character in host for character in ("*", "/", "\\", " ")):
            raise ValueError("host must be a single hostname or IP address")

        try:
            address = ipaddress.ip_address(host)
        except ValueError:
            return self

        if address.is_loopback or address.is_link_local or address.is_multicast:
            if not self.allow_private_network:
                raise ValueError(
                    "loopback, link-local, and multicast targets require explicit "
                    "private-network authorization"
                )
        elif address.is_private and not self.allow_private_network:
            raise ValueError(
                "private-network targets require explicit private-network authorization"
            )
        return self


@dataclass(frozen=True, slots=True)
class TLSObservation:
    protocol: str | None
    cipher_name: str | None
    alpn_protocol: str | None
    certificate_der: bytes | None


def _resolve_public_addresses(
    target: ConfiguredTLSTarget,
) -> tuple[str, ...]:
    records = socket.getaddrinfo(
        target.host,
        target.port,
        family=socket.AF_UNSPEC,
        type=socket.SOCK_STREAM,
    )
    addresses: set[str] = set()
    for _family, _socket_type, _protocol, _canonical_name, sockaddr in records:
        address = str(sockaddr[0])
        if address.startswith("::ffff:"):
            address = address.removeprefix("::ffff:")
        try:
            parsed = ipaddress.ip_address(address)
        except ValueError as error:
            raise ValueError(
                f"Target resolved to an invalid address: {address}"
            ) from error
        if parsed.is_private or parsed.is_loopback or parsed.is_link_local:
            if not target.allow_private_network:
                raise PermissionError(
                    "Target resolved to a private network address. "
                    "Explicit private-network authorization is required."
                )
        addresses.add(address)
    if not addresses:
        raise ValueError("Target did not resolve to any usable address")
    return tuple(sorted(addresses))


def resolve_tls_addresses(target: ConfiguredTLSTarget) -> tuple[str, ...]:
    """Resolve a configured target and enforce network scope."""
    return _resolve_public_addresses(target)


def inspect_configured_tls(
    target: ConfiguredTLSTarget,
    project_id: UUID,
) -> DiscoveryResult:
    """Inspect one explicitly authorised TLS target.

    The returned evidence contains public handshake observations and public
    certificate DER where supplied. Private key material is not accepted or
    persisted.
    """
    observation = _observe_tls(target)
    evidence_entries: list[Evidence] = []
    assets: list[CryptographicAsset] = []

    certificate_der = observation.certificate_der
    if certificate_der is None:
        payload = (
            f"{observation.protocol or ''}|"
            f"{observation.cipher_name or ''}|"
            f"{observation.alpn_protocol or ''}"
        ).encode()
    else:
        payload = certificate_der

    evidence = Evidence(
        source_type=EvidenceSourceType.TLS,
        source_ref=f"tls://{target.host}:{target.port}",
        collector=COLLECTOR,
        collector_version=COLLECTOR_VERSION,
        observation_status=ObservationStatus.OBSERVED,
        confidence=1.0,
        payload_sha256=hashlib.sha256(payload).hexdigest(),
    )
    evidence_entries.append(evidence)

    if observation.protocol:
        assets.append(
            CryptographicAsset(
                project_id=project_id,
                asset_type=AssetType.PROTOCOL,
                name=f"TLS/{observation.protocol}",
                observation_status=ObservationStatus.OBSERVED,
                evidence_ids=(evidence.evidence_id,),
            )
        )
    if observation.cipher_name:
        assets.append(
            CryptographicAsset(
                project_id=project_id,
                asset_type=AssetType.ALGORITHM,
                name=observation.cipher_name,
                observation_status=ObservationStatus.OBSERVED,
                evidence_ids=(evidence.evidence_id,),
            )
        )

    if certificate_der is not None:
        certificate = x509.load_der_x509_certificate(certificate_der)
        public_fingerprint = certificate.fingerprint(hashes.SHA256()).hex()
        assets.append(
            CryptographicAsset(
                project_id=project_id,
                asset_type=AssetType.CERTIFICATE,
                name=f"x509:{public_fingerprint}",
                observation_status=ObservationStatus.OBSERVED,
                evidence_ids=(evidence.evidence_id,),
            )
        )

    return DiscoveryResult(tuple(assets), tuple(evidence_entries))


def _observe_tls(target: ConfiguredTLSTarget) -> TLSObservation:
    addresses = _resolve_public_addresses(target)
    context = ssl.create_default_context()
    server_name = target.server_name or target.host
    last_error: OSError | ssl.SSLError | None = None

    for address in addresses:
        raw_socket: socket.socket | None = None
        try:
            raw_socket = socket.create_connection(
                (address, target.port),
                timeout=target.timeout_seconds,
            )
            with context.wrap_socket(
                raw_socket,
                server_hostname=server_name,
            ) as tls_socket:
                cipher = tls_socket.cipher()
                return TLSObservation(
                    protocol=tls_socket.version(),
                    cipher_name=cipher[0] if cipher is not None else None,
                    alpn_protocol=tls_socket.selected_alpn_protocol(),
                    certificate_der=tls_socket.getpeercert(binary_form=True),
                )
        except (OSError, ssl.SSLError) as error:
            last_error = error
            if raw_socket is not None:
                raw_socket.close()

    if last_error is not None:
        raise last_error
    raise OSError("TLS connection could not be established")
