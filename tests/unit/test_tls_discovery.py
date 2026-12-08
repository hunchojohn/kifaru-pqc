import socket
from typing import cast
from unittest.mock import Mock
from uuid import UUID

import pytest

from kifaru_pqc.core.models import AssetType
from kifaru_pqc.discovery.tls import (
    ConfiguredTLSTarget,
    inspect_configured_tls,
    resolve_tls_addresses,
)


def test_authorized_public_target() -> None:
    target = ConfiguredTLSTarget(
        host="example.com",
        port=443,
        authorization_reference="change-ticket/TLS-001",
    )

    assert target.host == "example.com"
    assert target.port == 443


@pytest.mark.parametrize(
    "host",
    ["127.0.0.1", "169.254.1.1", "10.0.0.1", "::1", "*"],
)
def test_unapproved_or_invalid_hosts_are_rejected(host: str) -> None:
    with pytest.raises(ValueError):
        ConfiguredTLSTarget(
            host=host,
            authorization_reference="change-ticket/TLS-002",
        )


def test_private_target_requires_explicit_authorization() -> None:
    target = ConfiguredTLSTarget(
        host="10.20.30.40",
        authorization_reference="change-ticket/TLS-003",
        allow_private_network=True,
    )

    assert target.allow_private_network is True


def test_authorization_reference_is_required() -> None:
    with pytest.raises(ValueError):
        ConfiguredTLSTarget.model_validate({"host": "example.com"})


def test_private_dns_result_is_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    target = ConfiguredTLSTarget(
        host="internal.example",
        authorization_reference="change-ticket/TLS-004",
    )

    def getaddrinfo(
        host: str,
        port: int,
        family: int = 0,
        type: int = 0,
        proto: int = 0,
        flags: int = 0,
    ) -> list[
        tuple[socket.AddressFamily, socket.SocketKind, int, str, tuple[str, int]]
    ]:
        del host, port, family, type, proto, flags
        return [
            (
                socket.AF_INET,
                socket.SOCK_STREAM,
                6,
                "",
                ("10.0.0.10", 443),
            )
        ]

    monkeypatch.setattr(socket, "getaddrinfo", getaddrinfo)

    with pytest.raises(PermissionError):
        resolve_tls_addresses(target)


class FakeTLSSocket:
    def __enter__(self) -> "FakeTLSSocket":
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: object | None,
    ) -> None:
        return None

    def version(self) -> str:
        return "TLSv1.3"

    def cipher(self) -> tuple[str, str, int]:
        return ("TLS_AES_256_GCM_SHA384", "TLSv1.3", 256)

    def selected_alpn_protocol(self) -> str:
        return "h2"

    def getpeercert(self, binary_form: bool = False) -> bytes | None:
        del binary_form
        return None


class FakeSSLContext:
    def wrap_socket(
        self,
        raw_socket: object,
        server_hostname: str,
    ) -> FakeTLSSocket:
        del raw_socket, server_hostname
        return FakeTLSSocket()


def test_configured_tls_records_observed_handshake(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    target = ConfiguredTLSTarget(
        host="example.com",
        authorization_reference="change-ticket/TLS-005",
    )

    def getaddrinfo(
        host: str,
        port: int,
        family: int = 0,
        type: int = 0,
        proto: int = 0,
        flags: int = 0,
    ) -> list[
        tuple[socket.AddressFamily, socket.SocketKind, int, str, tuple[str, int]]
    ]:
        del host, port, family, type, proto, flags
        return [
            (
                socket.AF_INET,
                socket.SOCK_STREAM,
                6,
                "",
                ("8.8.8.8", 443),
            )
        ]

    def create_connection(
        address: tuple[str, int],
        timeout: float | None = None,
    ) -> socket.socket:
        del address, timeout
        return cast(socket.socket, Mock())

    def create_default_context() -> FakeSSLContext:
        return FakeSSLContext()

    monkeypatch.setattr(socket, "getaddrinfo", getaddrinfo)
    monkeypatch.setattr(socket, "create_connection", create_connection)
    monkeypatch.setattr(
        "kifaru_pqc.discovery.tls.ssl.create_default_context",
        create_default_context,
    )

    result = inspect_configured_tls(target, UUID(int=20))

    assert any(
        asset.asset_type == AssetType.PROTOCOL and asset.name == "TLS/TLSv1.3"
        for asset in result.assets
    )
    assert any(
        asset.asset_type == AssetType.ALGORITHM
        and asset.name == "TLS_AES_256_GCM_SHA384"
        for asset in result.assets
    )
