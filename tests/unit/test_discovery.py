import json
from pathlib import Path
from uuid import UUID

import pytest

from kifaru_pqc.core.models import AssetType, ObservationStatus
from kifaru_pqc.discovery import (
    discover_directory,
    discover_manifest,
    discover_source_file,
)


def test_package_json_dependency_discovery(tmp_path: Path) -> None:
    manifest = tmp_path / "package.json"
    manifest.write_text(
        json.dumps(
            {
                "dependencies": {"cryptography-js": "1.0.0", "express": "5.0.0"},
                "devDependencies": {"typescript": "5.0.0"},
            }
        ),
        encoding="utf-8",
    )

    result = discover_manifest(manifest, UUID(int=1))

    names = {asset.name for asset in result.assets}
    assert names == {"cryptography-js", "express", "typescript"}
    assert all(asset.asset_type == AssetType.DEPENDENCY for asset in result.assets)
    assert all(
        asset.observation_status == ObservationStatus.OBSERVED
        for asset in result.assets
    )
    assert len(result.evidence) == 1
    assert len(result.evidence[0].payload_sha256) == 64


def test_python_requirements_discovery(tmp_path: Path) -> None:
    manifest = tmp_path / "requirements.txt"
    manifest.write_text(
        "cryptography>=42.0\n# comment\npyjwt==2.10.1\n",
        encoding="utf-8",
    )

    result = discover_manifest(manifest, UUID(int=2))

    assert {asset.name for asset in result.assets} == {"cryptography", "pyjwt"}


def test_pyproject_discovery(tmp_path: Path) -> None:
    manifest = tmp_path / "pyproject.toml"
    manifest.write_text(
        """
[project]
dependencies = ["cryptography>=43", "pydantic>=2"]

[project.optional-dependencies]
dev = ["pytest>=8"]
""",
        encoding="utf-8",
    )

    result = discover_manifest(manifest, UUID(int=3))

    assert {asset.name for asset in result.assets} == {
        "cryptography",
        "pydantic",
        "pytest",
    }


def test_source_discovery_is_inferred(tmp_path: Path) -> None:
    source = tmp_path / "example.py"
    source.write_text(
        "from cryptography.hazmat.primitives import hashes\nhashes.SHA256()\n",
        encoding="utf-8",
    )

    result = discover_source_file(source, UUID(int=4))

    assert any(
        asset.asset_type == AssetType.LIBRARY and asset.name == "cryptography"
        for asset in result.assets
    )
    assert any(
        asset.asset_type == AssetType.ALGORITHM and asset.name == "SHA"
        for asset in result.assets
    )
    assert all(
        asset.observation_status == ObservationStatus.INFERRED
        for asset in result.assets
    )


def test_directory_discovery_skips_virtual_environment(tmp_path: Path) -> None:
    source = tmp_path / "main.py"
    source.write_text("from cryptography.hazmat import primitives\n", encoding="utf-8")
    skipped = tmp_path / "node_modules"
    skipped.mkdir()
    (skipped / "package.js").write_text(
        "const crypto = require('node:crypto');",
        encoding="utf-8",
    )

    result = discover_directory(tmp_path, UUID(int=5))

    assert any(asset.name == "cryptography" for asset in result.assets)
    assert all(
        "node_modules" not in evidence.source_ref for evidence in result.evidence
    )


def test_directory_discovery_skips_symlinks(tmp_path: Path) -> None:
    outside = tmp_path.parent / "kifaru-outside-source.py"
    outside.write_text(
        "from cryptography.hazmat import primitives\n",
        encoding="utf-8",
    )
    link = tmp_path / "outside-link.py"
    try:
        link.symlink_to(outside)
    except OSError:
        pytest.skip("Symbolic links are unavailable on this platform")

    result = discover_directory(tmp_path, UUID(int=7))

    assert all(
        "outside-link.py" not in evidence.source_ref for evidence in result.evidence
    )
    outside.unlink(missing_ok=True)


@pytest.mark.parametrize(
    "name",
    ["package.json", "package-lock.json", "pyproject.toml", "requirements.txt"],
)
def test_supported_manifest_names_are_discoverable(
    name: str,
    tmp_path: Path,
) -> None:
    path = tmp_path / name
    if name.endswith(".json"):
        path.write_text("{}", encoding="utf-8")
    elif name == "pyproject.toml":
        path.write_text("[project]\nname='example'\n", encoding="utf-8")
    else:
        path.write_text("", encoding="utf-8")

    result = discover_directory(tmp_path, UUID(int=6))

    assert len(result.evidence) == 1
