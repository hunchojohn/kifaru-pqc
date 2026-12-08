import pytest
from fastapi import HTTPException
from starlette.requests import Request
from starlette.types import Scope

from kifaru_pqc.api.security import configured_api_key, require_api_key


def test_api_key_must_meet_minimum_length(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("KIFARU_API_KEY", "short")

    assert configured_api_key() is None


def test_api_key_accepts_strong_secret(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    secret = "A" * 32
    monkeypatch.setenv("KIFARU_API_KEY", secret)
    scope: Scope = {
        "type": "http",
        "headers": [(b"x-kifaru-api-key", secret.encode("ascii"))],
    }
    request = Request(scope)

    require_api_key(request)


def test_api_key_rejects_missing_header(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("KIFARU_API_KEY", "A" * 32)
    scope: Scope = {"type": "http", "headers": []}
    request = Request(scope)

    try:
        require_api_key(request)
    except HTTPException as error:
        assert error.status_code == 401
    else:
        raise AssertionError("Missing API key should be rejected")


def test_api_key_rejects_unconfigured_server(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("KIFARU_API_KEY", raising=False)
    scope: Scope = {"type": "http", "headers": []}
    request = Request(scope)

    try:
        require_api_key(request)
    except HTTPException as error:
        assert error.status_code == 503
    else:
        raise AssertionError("Unconfigured API key should fail closed")
