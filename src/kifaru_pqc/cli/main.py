"""Local command-line entry points for Kifaru PQC."""

import json
import os
from pathlib import Path
from typing import Annotated
from uuid import UUID

import typer
from alembic import command
from alembic.config import Config

from kifaru_pqc.core.models import CryptographicAsset, Evidence
from kifaru_pqc.discovery import (
    discover_directory,
    inspect_certificate,
)
from kifaru_pqc.discovery.tls import (
    ConfiguredTLSTarget,
    inspect_configured_tls,
)

app = typer.Typer(
    name="kifaru-pqc",
    help="Kifaru PQC cryptographic discovery tools.",
    no_args_is_help=True,
)


def _json_result(
    assets: tuple[CryptographicAsset, ...],
    evidence: tuple[Evidence, ...],
) -> str:
    asset_payload = [asset.model_dump(mode="json") for asset in assets]
    evidence_payload = [item.model_dump(mode="json") for item in evidence]
    return json.dumps(
        {"assets": asset_payload, "evidence": evidence_payload},
        indent=2,
        sort_keys=True,
    )


@app.command("version")
def version() -> None:
    """Show the Kifaru PQC package version."""
    from kifaru_pqc import __version__

    typer.echo(__version__)


@app.command("inspect-directory")
def inspect_directory(
    root: Path,
    project_id: Annotated[UUID, typer.Option("--project-id")],
    json_output: Annotated[bool, typer.Option("--json")] = False,
) -> None:
    """Inspect local source files and dependency manifests."""
    if not root.exists():
        raise typer.BadParameter("Directory does not exist")
    if not root.is_dir():
        raise typer.BadParameter("Root must be a directory")

    result = discover_directory(root, project_id)
    if json_output:
        typer.echo(
            _json_result(
                result.assets,
                result.evidence,
            )
        )
        return

    typer.echo(f"Discovered {len(result.assets)} assets")
    for asset in result.assets:
        typer.echo(f"- {asset.asset_type.value}: {asset.name}")


@app.command("inspect-certificate")
def inspect_certificate_command(
    path: Path,
    project_id: Annotated[UUID, typer.Option("--project-id")],
    json_output: Annotated[bool, typer.Option("--json")] = False,
) -> None:
    """Inspect a local public PEM or DER certificate."""
    if not path.is_file():
        raise typer.BadParameter("Certificate path must be a file")

    result = inspect_certificate(path, project_id)
    if json_output:
        typer.echo(_json_result(result.assets, result.evidence))
        return

    typer.echo(f"Inspected {len(result.assets)} public certificates")
    for asset in result.assets:
        typer.echo(f"- {asset.asset_type.value}: {asset.name}")


@app.command("inspect-tls")
def inspect_tls(
    host: str,
    project_id: Annotated[UUID, typer.Option("--project-id")],
    authorization_reference: Annotated[
        str,
        typer.Option("--authorization-reference"),
    ],
    port: Annotated[
        int,
        typer.Option("--port", min=1, max=65535),
    ] = 443,
    server_name: Annotated[
        str | None,
        typer.Option("--server-name"),
    ] = None,
    timeout_seconds: Annotated[
        float,
        typer.Option("--timeout"),
    ] = 5.0,
    allow_private_network: Annotated[
        bool,
        typer.Option("--allow-private-network"),
    ] = False,
    json_output: Annotated[bool, typer.Option("--json")] = False,
) -> None:
    """Inspect one explicitly authorised TLS endpoint."""
    target = ConfiguredTLSTarget(
        host=host,
        port=port,
        server_name=server_name,
        timeout_seconds=timeout_seconds,
        authorization_reference=authorization_reference,
        allow_private_network=allow_private_network,
    )
    result = inspect_configured_tls(target, project_id)

    if json_output:
        typer.echo(_json_result(result.assets, result.evidence))
        return

    typer.echo(f"Observed {len(result.assets)} TLS assets")
    for asset in result.assets:
        typer.echo(f"- {asset.asset_type.value}: {asset.name}")


@app.command("db-upgrade")
def db_upgrade(
    revision: str = typer.Argument("head"),
) -> None:
    """Apply Alembic database migrations."""
    database_url = os.environ.get("KIFARU_DATABASE_URL")
    if not database_url:
        raise typer.BadParameter("KIFARU_DATABASE_URL must be configured")

    os.environ["KIFARU_DATABASE_URL"] = database_url
    config = Config("alembic.ini")
    command.upgrade(config, revision)
    typer.echo(f"Database migrated to {revision}")
