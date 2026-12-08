from pathlib import Path

from typer.testing import CliRunner

from kifaru_pqc.cli.main import app

runner = CliRunner()


def test_version_command() -> None:
    result = runner.invoke(app, ["version"])

    assert result.exit_code == 0
    assert "0.1.0" in result.stdout


def test_directory_command(tmp_path: Path) -> None:
    (tmp_path / "package.json").write_text(
        '{"dependencies":{"cryptography-js":"1.0.0"}}',
        encoding="utf-8",
    )

    result = runner.invoke(
        app,
        [
            "inspect-directory",
            str(tmp_path),
            "--project-id",
            "00000000-0000-0000-0000-000000000001",
            "--json",
        ],
    )

    assert result.exit_code == 0
    assert "cryptography-js" in result.stdout
