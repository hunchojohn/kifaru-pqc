"""FastAPI application for Kifaru PQC inventory operations."""

import os
from collections.abc import AsyncGenerator, Iterator
from contextlib import asynccontextmanager
from typing import Annotated
from uuid import UUID

from fastapi import Depends, FastAPI, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import Response

from kifaru_pqc.api.security import configured_api_key, require_api_key
from kifaru_pqc.core.models import (
    CryptographicAsset,
    ObservationStatus,
    Organisation,
    Project,
)
from kifaru_pqc.persistence import engine_for_database_url
from kifaru_pqc.persistence.models import (
    CryptographicAssetRecord,
    OrganisationRecord,
    ProjectRecord,
)


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    async def dispatch(
        self,
        request: Request,
        call_next: RequestResponseEndpoint,
    ) -> Response:
        response = await call_next(request)
        response.headers["Cache-Control"] = "no-store"
        response.headers["Pragma"] = "no-cache"
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "no-referrer"
        if request.url.scheme == "https":
            response.headers["Strict-Transport-Security"] = (
                "max-age=31536000; includeSubDomains"
            )
        return response


def database_url() -> str:
    return os.environ.get("KIFARU_DATABASE_URL", "sqlite:///./kifaru.db")


def build_engine(database_url: str) -> Engine:
    return engine_for_database_url(database_url)


_engine = build_engine(database_url())
SessionLocal = sessionmaker(bind=_engine, expire_on_commit=False)


@asynccontextmanager
async def lifespan(application: FastAPI) -> AsyncGenerator[None, None]:
    del application
    if configured_api_key() is None:
        raise RuntimeError(
            "KIFARU_API_KEY must be configured with at least 32 characters"
        )
    yield


app = FastAPI(
    title="Kifaru PQC",
    version="0.1.0",
    description="Evidence-based cryptographic inventory API.",
    lifespan=lifespan,
    dependencies=[Depends(require_api_key)],
)

app.add_middleware(SecurityHeadersMiddleware)


def get_session() -> Iterator[Session]:
    with SessionLocal() as session:
        yield session


@app.post(
    "/organisations",
    response_model=Organisation,
    status_code=status.HTTP_201_CREATED,
)
def create_organisation(
    organisation: Organisation,
    session: Annotated[Session, Depends(get_session)],
) -> Organisation:
    record = OrganisationRecord(
        organisation_id=organisation.organisation_id,
        name=organisation.name,
        created_at=organisation.created_at,
    )
    session.add(record)
    session.commit()
    return organisation


@app.post(
    "/organisations/{organisation_id}/projects",
    response_model=Project,
    status_code=status.HTTP_201_CREATED,
)
def create_project(
    organisation_id: UUID,
    project: Project,
    session: Annotated[Session, Depends(get_session)],
) -> Project:
    if project.organisation_id != organisation_id:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="Project organisation_id must match the URL organisation.",
        )

    organisation = session.get(OrganisationRecord, organisation_id)
    if organisation is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)

    record = ProjectRecord(
        project_id=project.project_id,
        organisation_id=organisation_id,
        name=project.name,
        created_at=project.created_at,
    )
    session.add(record)
    session.commit()
    return project


@app.post(
    "/organisations/{organisation_id}/projects/{project_id}/assets",
    response_model=CryptographicAsset,
    status_code=status.HTTP_201_CREATED,
)
def create_asset(
    organisation_id: UUID,
    project_id: UUID,
    asset: CryptographicAsset,
    session: Annotated[Session, Depends(get_session)],
) -> CryptographicAsset:
    if asset.project_id != project_id:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="Asset project_id must match the URL project.",
        )

    project = session.get(ProjectRecord, project_id)
    if project is None or project.organisation_id != organisation_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)

    record = CryptographicAssetRecord(
        asset_id=asset.asset_id,
        project_id=project_id,
        asset_type=asset.asset_type,
        name=asset.name,
        observation_status=asset.observation_status,
        provider_name=asset.provider_name,
        provider_version=asset.provider_version,
        first_seen_at=asset.first_seen_at,
        last_seen_at=asset.last_seen_at,
    )
    record.evidence_ids = [str(evidence_id) for evidence_id in asset.evidence_ids]
    session.add(record)
    session.commit()
    return asset


@app.get(
    "/organisations/{organisation_id}/projects/{project_id}/assets",
    response_model=list[CryptographicAsset],
)
def list_assets(
    organisation_id: UUID,
    project_id: UUID,
    session: Annotated[Session, Depends(get_session)],
    observation_status: Annotated[
        ObservationStatus | None,
        Query(),
    ] = None,
    limit: Annotated[int, Query(ge=1, le=1000)] = 100,
) -> list[CryptographicAsset]:
    project = session.get(ProjectRecord, project_id)
    if project is None or project.organisation_id != organisation_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)

    statement = select(CryptographicAssetRecord).where(
        CryptographicAssetRecord.project_id == project_id
    )
    if observation_status is not None:
        statement = statement.where(
            CryptographicAssetRecord.observation_status == observation_status
        )
    statement = statement.limit(limit)
    records = session.scalars(statement).all()

    return [
        CryptographicAsset(
            asset_id=record.asset_id,
            project_id=record.project_id,
            asset_type=record.asset_type,
            name=record.name,
            observation_status=record.observation_status,
            evidence_ids=tuple(UUID(value) for value in record.evidence_ids),
            provider_name=record.provider_name,
            provider_version=record.provider_version,
            first_seen_at=record.first_seen_at,
            last_seen_at=record.last_seen_at,
        )
        for record in records
    ]
