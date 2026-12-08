"""Read-only cryptographic asset discovery."""

from pathlib import Path
from uuid import UUID

from kifaru_pqc.core.models import CryptographicAsset, Evidence
from kifaru_pqc.discovery.certificates import inspect_certificate
from kifaru_pqc.discovery.manifests import discover_manifest
from kifaru_pqc.discovery.models import DiscoveryResult
from kifaru_pqc.discovery.source import discover_source_file
from kifaru_pqc.discovery.tls import (
    ConfiguredTLSTarget,
    inspect_configured_tls,
    resolve_tls_addresses,
)

SKIPPED_DIRECTORIES = frozenset(
    {
        ".git",
        ".venv",
        "node_modules",
        "__pycache__",
        "dist",
        "build",
        "site",
    }
)

SUPPORTED_SOURCE_SUFFIXES = frozenset(
    {".py", ".js", ".jsx", ".ts", ".tsx", ".java", ".cs", ".go", ".rs"}
)
SUPPORTED_CERTIFICATE_SUFFIXES = frozenset({".pem", ".crt", ".cer", ".der"})
MAX_DISCOVERY_FILE_BYTES = 10 * 1024 * 1024


def discover_directory(root: Path, project_id: UUID) -> DiscoveryResult:
    assets: list[CryptographicAsset] = []
    evidence: list[Evidence] = []
    resolved_root = root.resolve()
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        if path.is_symlink():
            continue
        resolved_path = path.resolve()
        if resolved_root not in resolved_path.parents:
            continue
        if path.stat().st_size > MAX_DISCOVERY_FILE_BYTES:
            continue
        if any(part in SKIPPED_DIRECTORIES for part in path.parts):
            continue
        if path.name in {
            "package.json",
            "package-lock.json",
            "pyproject.toml",
        } or (path.name.startswith("requirements") and path.suffix in {".txt", ".in"}):
            result = discover_manifest(path, project_id)
            assets.extend(result.assets)
            evidence.extend(result.evidence)
        elif path.suffix in SUPPORTED_SOURCE_SUFFIXES:
            result = discover_source_file(path, project_id)
            assets.extend(result.assets)
            evidence.extend(result.evidence)
        elif path.suffix.lower() in SUPPORTED_CERTIFICATE_SUFFIXES:
            result = inspect_certificate(path, project_id)
            assets.extend(result.assets)
            evidence.extend(result.evidence)
    return DiscoveryResult(tuple(assets), tuple(evidence))


__all__ = [
    "DiscoveryResult",
    "discover_directory",
    "discover_manifest",
    "discover_source_file",
    "inspect_certificate",
    "ConfiguredTLSTarget",
    "inspect_configured_tls",
    "resolve_tls_addresses",
]
