import os
from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, inspect


def test_initial_migration_creates_inventory_schema(tmp_path: Path) -> None:
    database_path = tmp_path / "inventory.sqlite"
    database_url = f"sqlite:///{database_path}"
    previous_url = os.environ.get("KIFARU_DATABASE_URL")
    os.environ["KIFARU_DATABASE_URL"] = database_url

    try:
        config = Config("alembic.ini")
        command.upgrade(config, "head")

        engine = create_engine(database_url)
        inspector = inspect(engine)
        table_names = set(inspector.get_table_names())
        assert {
            "organisations",
            "projects",
            "evidence",
            "cryptographic_assets",
            "provider_capabilities",
            "findings",
            "scans",
        }.issubset(table_names)
        engine.dispose()

        command.downgrade(config, "base")
        assert database_path.exists()
    finally:
        if previous_url is None:
            os.environ.pop("KIFARU_DATABASE_URL", None)
        else:
            os.environ["KIFARU_DATABASE_URL"] = previous_url
