"""Typed discovery result records."""

from dataclasses import dataclass

from kifaru_pqc.core.models import CryptographicAsset, Evidence


@dataclass(frozen=True, slots=True)
class DiscoveryResult:
    assets: tuple[CryptographicAsset, ...]
    evidence: tuple[Evidence, ...]
