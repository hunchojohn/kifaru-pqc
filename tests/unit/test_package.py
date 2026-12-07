import tomllib
from pathlib import Path

import kifaru_pqc


def test_package_import() -> None:
    assert kifaru_pqc.__version__ == "0.1.0"


def test_project_metadata_is_valid() -> None:
    pyproject = Path(__file__).parents[2] / "pyproject.toml"

    with pyproject.open("rb") as handle:
        metadata = tomllib.load(handle)

    project = metadata["project"]
    assert project["name"] == "kifaru-pqc"
    assert project["requires-python"] == ">=3.12,<3.13"
    assert project["version"] == "0.1.0"


def test_no_scanner_api_is_exposed() -> None:
    assert not hasattr(kifaru_pqc, "scan")
    assert not hasattr(kifaru_pqc, "calculate_risk")


def test_quality_configuration_is_present() -> None:
    pyproject = Path(__file__).parents[2] / "pyproject.toml"

    with pyproject.open("rb") as handle:
        metadata = tomllib.load(handle)

    assert metadata["tool"]["pytest"]["ini_options"]["testpaths"] == ["tests"]
    assert metadata["tool"]["ruff"]["target-version"] == "py312"
    assert metadata["tool"]["pyright"]["typeCheckingMode"] == "strict"
