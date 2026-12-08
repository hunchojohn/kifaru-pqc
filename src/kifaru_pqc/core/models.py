"""Typed domain models for cryptographic inventory and evidence."""

from datetime import UTC, datetime
from enum import StrEnum
from typing import Annotated
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


def utc_now() -> datetime:
    return datetime.now(UTC)


class ObservationStatus(StrEnum):
    OBSERVED = "observed"
    INFERRED = "inferred"
    UNKNOWN = "unknown"


class AssetType(StrEnum):
    ALGORITHM = "algorithm"
    CERTIFICATE = "certificate"
    DEPENDENCY = "dependency"
    KEY = "key"
    LIBRARY = "library"
    PROTOCOL = "protocol"
    CONFIGURATION = "configuration"
    PROVIDER = "provider"


class EvidenceSourceType(StrEnum):
    FILESYSTEM = "filesystem"
    SOURCE_CODE = "source_code"
    PACKAGE_MANIFEST = "package_manifest"
    CERTIFICATE = "certificate"
    TLS = "tls"
    SSH = "ssh"
    PROVIDER = "provider"
    INTEGRATION = "integration"


class ScanStatus(StrEnum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


Confidence = Annotated[
    float,
    Field(ge=0.0, le=1.0),
]


class DomainModel(BaseModel):
    model_config = ConfigDict(extra="forbid", populate_by_name=True)


class Organisation(DomainModel):
    organisation_id: UUID = Field(default_factory=uuid4)
    name: str = Field(min_length=1, max_length=200)
    created_at: datetime = Field(default_factory=utc_now)


class Project(DomainModel):
    project_id: UUID = Field(default_factory=uuid4)
    organisation_id: UUID
    name: str = Field(min_length=1, max_length=200)
    created_at: datetime = Field(default_factory=utc_now)


class Evidence(DomainModel):
    evidence_id: UUID = Field(default_factory=uuid4)
    source_type: EvidenceSourceType
    source_ref: str = Field(min_length=1, max_length=1000)
    collector: str = Field(min_length=1, max_length=200)
    collector_version: str = Field(min_length=1, max_length=100)
    collected_at: datetime = Field(default_factory=utc_now)
    observation_status: ObservationStatus
    confidence: Confidence
    payload_sha256: str

    @field_validator("payload_sha256")
    @classmethod
    def validate_payload_hash(cls, value: str) -> str:
        if len(value) != 64:
            raise ValueError("payload_sha256 must contain exactly 64 characters")
        if any(character not in "0123456789abcdef" for character in value.lower()):
            raise ValueError("payload_sha256 must be a hexadecimal SHA-256 digest")
        return value.lower()


class CryptographicAsset(DomainModel):
    asset_id: UUID = Field(default_factory=uuid4)
    project_id: UUID
    asset_type: AssetType
    name: str = Field(min_length=1, max_length=300)
    observation_status: ObservationStatus
    evidence_ids: tuple[UUID, ...] = Field(default_factory=tuple)
    provider_name: str | None = Field(default=None, max_length=200)
    provider_version: str | None = Field(default=None, max_length=100)
    first_seen_at: datetime = Field(default_factory=utc_now)
    last_seen_at: datetime = Field(default_factory=utc_now)

    @model_validator(mode="after")
    def validate_observation_range(self) -> "CryptographicAsset":
        if self.last_seen_at < self.first_seen_at:
            raise ValueError("last_seen_at must not precede first_seen_at")
        return self


class ProviderCapability(DomainModel):
    provider_id: UUID = Field(default_factory=uuid4)
    name: str = Field(min_length=1, max_length=200)
    version: str | None = Field(default=None, max_length=100)
    supported_algorithms: tuple[str, ...] = Field(default_factory=tuple)
    observed_at: datetime = Field(default_factory=utc_now)
    evidence_id: UUID


class FindingFactor(DomainModel):
    code: str = Field(min_length=1, max_length=100)
    description: str = Field(min_length=1, max_length=1000)
    evidence_ids: tuple[UUID, ...] = Field(default_factory=tuple)


class Finding(DomainModel):
    finding_id: UUID = Field(default_factory=uuid4)
    project_id: UUID
    asset_id: UUID
    rule_id: str = Field(min_length=1, max_length=200)
    rule_version: str = Field(min_length=1, max_length=100)
    observation_status: ObservationStatus
    summary: str = Field(min_length=1, max_length=2000)
    evidence_ids: tuple[UUID, ...] = Field(default_factory=tuple)
    factors: tuple[FindingFactor, ...] = Field(default_factory=tuple)
    created_at: datetime = Field(default_factory=utc_now)


class Scan(DomainModel):
    scan_id: UUID = Field(default_factory=uuid4)
    project_id: UUID
    status: ScanStatus = ScanStatus.PENDING
    requested_at: datetime = Field(default_factory=utc_now)
    started_at: datetime | None = None
    completed_at: datetime | None = None

    @model_validator(mode="after")
    def validate_scan_range(self) -> "Scan":
        if self.started_at is not None and self.completed_at is not None:
            if self.completed_at < self.started_at:
                raise ValueError("completed_at must not precede started_at")
        return self
