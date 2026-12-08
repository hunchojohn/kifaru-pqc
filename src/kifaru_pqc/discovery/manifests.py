"""Dependency-manifest discovery with no network access."""

import json
import tomllib
from pathlib import Path
from typing import cast
from uuid import UUID

from kifaru_pqc.core.models import (
    AssetType,
    CryptographicAsset,
    Evidence,
    EvidenceSourceType,
    ObservationStatus,
)
from kifaru_pqc.discovery.models import DiscoveryResult

COLLECTOR = "kifaru-manifest-discovery"
COLLECTOR_VERSION = "0.1.0"
MAX_MANIFEST_BYTES = 10 * 1024 * 1024


def _object_dict(value: object) -> dict[str, object] | None:
    if not isinstance(value, dict):
        return None
    return cast(dict[str, object], value)


def _json_object(payload: bytes) -> dict[str, object] | None:
    return _object_dict(json.loads(payload))


def _string_list(value: object) -> tuple[str, ...]:
    if not isinstance(value, list):
        return ()
    items = cast(list[object], value)
    return tuple(item for item in items if isinstance(item, str))


def _evidence(
    path: Path,
    payload: bytes,
    observation_status: ObservationStatus,
    confidence: float,
) -> Evidence:
    import hashlib

    return Evidence(
        source_type=EvidenceSourceType.PACKAGE_MANIFEST,
        source_ref=str(path),
        collector=COLLECTOR,
        collector_version=COLLECTOR_VERSION,
        observation_status=observation_status,
        confidence=confidence,
        payload_sha256=hashlib.sha256(payload).hexdigest(),
    )


def _dependency_asset(
    project_id: UUID,
    name: str,
    evidence: Evidence,
) -> CryptographicAsset:
    return CryptographicAsset(
        project_id=project_id,
        asset_type=AssetType.DEPENDENCY,
        name=name,
        observation_status=ObservationStatus.OBSERVED,
        evidence_ids=(evidence.evidence_id,),
    )


def discover_manifest(path: Path, project_id: UUID) -> DiscoveryResult:
    if path.stat().st_size > MAX_MANIFEST_BYTES:
        raise ValueError("Manifest exceeds the 10 MiB discovery size limit")
    payload = path.read_bytes()
    evidence = _evidence(
        path,
        payload,
        ObservationStatus.OBSERVED,
        0.95,
    )
    names: set[str] = set()

    if path.name == "package.json":
        document = _json_object(payload)
        if document is None:
            return DiscoveryResult((), (evidence,))
        for field in ("dependencies", "devDependencies", "optionalDependencies"):
            dependencies = _object_dict(document.get(field))
            if dependencies is not None:
                names.update(name for name in dependencies if name.strip())
    elif path.name == "package-lock.json":
        document = _json_object(payload)
        if document is None:
            return DiscoveryResult((), (evidence,))
        packages = _object_dict(document.get("packages"))
        if packages is not None:
            for package_path in packages:
                if not package_path:
                    continue
                name = package_path.rsplit("node_modules/", 1)[-1]
                if name:
                    names.add(name)
        dependencies = _object_dict(document.get("dependencies"))
        if dependencies is not None:
            names.update(name for name in dependencies if name.strip())
    elif path.name == "pyproject.toml":
        document = tomllib.loads(payload.decode("utf-8"))
        project = _object_dict(document.get("project"))
        if project is not None:
            runtime_dependencies = project.get("dependencies")
            optional_dependencies = _object_dict(project.get("optional-dependencies"))
            for item in _string_list(runtime_dependencies):
                name = dependency_name(item)
                if name:
                    names.add(name)
            if optional_dependencies is not None:
                for items in optional_dependencies.values():
                    names.update(
                        name
                        for item in _string_list(items)
                        if (name := dependency_name(item))
                    )
    elif path.name.startswith("requirements") and path.suffix in {".txt", ".in"}:
        for raw_line in payload.decode("utf-8", errors="replace").splitlines():
            line = raw_line.strip()
            if not line or line.startswith(("#", "-r", "-c")):
                continue
            name = dependency_name(line)
            if name:
                names.add(name)

    names.discard("")
    assets = tuple(
        _dependency_asset(project_id, name, evidence) for name in sorted(names)
    )
    return DiscoveryResult(assets, (evidence,))


def dependency_name(requirement: str) -> str:
    requirement = requirement.strip()
    if not requirement:
        return ""
    if requirement.startswith(("git+", "http://", "https://", "file:")):
        return ""

    separators = ("<=", ">=", "==", "~=", "!=", "<", ">", "[", ";", " ")
    for separator in separators:
        if separator in requirement:
            requirement = requirement.split(separator, 1)[0]
    requirement = requirement.strip()
    if requirement.startswith("-"):
        return ""
    return requirement
