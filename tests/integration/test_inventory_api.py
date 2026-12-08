from collections.abc import Iterator

import pytest
from fastapi import HTTPException
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from kifaru_pqc.api.app import (
    create_asset,
    create_organisation,
    create_project,
    list_assets,
)
from kifaru_pqc.core.models import (
    AssetType,
    CryptographicAsset,
    ObservationStatus,
    Organisation,
    Project,
)
from kifaru_pqc.persistence import Base


@pytest.fixture
def session_factory() -> Iterator[sessionmaker[Session]]:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine, expire_on_commit=False)
    yield factory
    engine.dispose()


def test_create_inventory_hierarchy(session_factory: sessionmaker[Session]) -> None:
    with session_factory() as session:
        organisation = create_organisation(
            Organisation(name="Example Organisation"),
            session,
        )
        project = create_project(
            organisation.organisation_id,
            Project(
                organisation_id=organisation.organisation_id,
                name="Example Project",
            ),
            session,
        )
        asset = create_asset(
            organisation.organisation_id,
            project.project_id,
            CryptographicAsset(
                project_id=project.project_id,
                asset_type=AssetType.DEPENDENCY,
                name="example-library",
                observation_status=ObservationStatus.OBSERVED,
            ),
            session,
        )

        assets = list_assets(
            organisation.organisation_id,
            project.project_id,
            session,
        )

    assert asset.name == "example-library"
    assert len(assets) == 1
    assert assets[0].name == "example-library"


def test_asset_cannot_cross_project_boundary(
    session_factory: sessionmaker[Session],
) -> None:
    with session_factory() as session:
        organisation = create_organisation(
            Organisation(name="Example Organisation"),
            session,
        )
        first_project = create_project(
            organisation.organisation_id,
            Project(
                organisation_id=organisation.organisation_id,
                name="First Project",
            ),
            session,
        )
        second_project = create_project(
            organisation.organisation_id,
            Project(
                organisation_id=organisation.organisation_id,
                name="Second Project",
            ),
            session,
        )

        with pytest.raises(HTTPException) as error:
            create_asset(
                organisation.organisation_id,
                first_project.project_id,
                CryptographicAsset(
                    project_id=second_project.project_id,
                    asset_type=AssetType.DEPENDENCY,
                    name="misplaced-library",
                    observation_status=ObservationStatus.OBSERVED,
                ),
                session,
            )

    assert error.value.status_code == 422
