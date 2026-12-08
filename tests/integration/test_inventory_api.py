from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from kifaru_pqc.api.app import app, get_session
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


@pytest.fixture
def client(session_factory: sessionmaker[Session]) -> Iterator[TestClient]:
    def override_session() -> Iterator[Session]:
        with session_factory() as session:
            yield session

    app.dependency_overrides[get_session] = override_session
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def test_create_inventory_hierarchy(client: TestClient) -> None:
    organisation_response = client.post(
        "/organisations",
        json={
            "name": "Example Organisation",
        },
    )
    assert organisation_response.status_code == 201
    organisation_id = organisation_response.json()["organisation_id"]

    project_response = client.post(
        f"/organisations/{organisation_id}/projects",
        json={
            "organisation_id": organisation_id,
            "name": "Example Project",
        },
    )
    assert project_response.status_code == 201
    project_id = project_response.json()["project_id"]

    asset_response = client.post(
        f"/organisations/{organisation_id}/projects/{project_id}/assets",
        json={
            "project_id": project_id,
            "asset_type": "dependency",
            "name": "example-library",
            "observation_status": "observed",
            "evidence_ids": [],
        },
    )
    assert asset_response.status_code == 201

    list_response = client.get(
        f"/organisations/{organisation_id}/projects/{project_id}/assets"
    )
    assert list_response.status_code == 200
    assert list_response.json()[0]["name"] == "example-library"


def test_asset_cannot_cross_project_boundary(client: TestClient) -> None:
    organisation_response = client.post(
        "/organisations",
        json={"name": "Example Organisation"},
    )
    organisation_id = organisation_response.json()["organisation_id"]

    first_project = client.post(
        f"/organisations/{organisation_id}/projects",
        json={
            "organisation_id": organisation_id,
            "name": "First Project",
        },
    )
    second_project = client.post(
        f"/organisations/{organisation_id}/projects",
        json={
            "organisation_id": organisation_id,
            "name": "Second Project",
        },
    )
    first_project_id = first_project.json()["project_id"]
    second_project_id = second_project.json()["project_id"]

    response = client.post(
        f"/organisations/{organisation_id}/projects/{first_project_id}/assets",
        json={
            "project_id": second_project_id,
            "asset_type": "dependency",
            "name": "misplaced-library",
            "observation_status": "observed",
        },
    )

    assert response.status_code == 422
