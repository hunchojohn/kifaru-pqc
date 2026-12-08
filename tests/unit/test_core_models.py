from datetime import UTC, datetime, timedelta
from uuid import UUID

import pytest
from hypothesis import given
from hypothesis import strategies as st
from pydantic import ValidationError

from kifaru_pqc.core import (
    AssetType,
    CryptographicAsset,
    Evidence,
    EvidenceSourceType,
    Finding,
    FindingFactor,
    ObservationStatus,
    Organisation,
    Project,
    ProviderCapability,
    Scan,
    ScanStatus,
)


def test_organisation_project_and_asset_are_typed() -> None:
    organisation = Organisation(name="Example Organisation")
    project = Project(
        organisation_id=organisation.organisation_id,
        name="Example Project",
    )
    evidence = Evidence(
        source_type=EvidenceSourceType.PACKAGE_MANIFEST,
        source_ref="package-lock.json",
        collector="manifest-reader",
        collector_version="0.1.0",
        observation_status=ObservationStatus.OBSERVED,
        confidence=1.0,
        payload_sha256="A" * 64,
    )
    asset = CryptographicAsset(
        project_id=project.project_id,
        asset_type=AssetType.DEPENDENCY,
        name="example-crypto-library",
        observation_status=ObservationStatus.OBSERVED,
        evidence_ids=(evidence.evidence_id,),
    )

    assert isinstance(organisation.organisation_id, UUID)
    assert asset.project_id == project.project_id
    assert evidence.payload_sha256 == "a" * 64


def test_observation_statuses_remain_distinct() -> None:
    assert ObservationStatus.OBSERVED.value == "observed"
    assert ObservationStatus.INFERRED.value == "inferred"
    assert ObservationStatus.UNKNOWN.value == "unknown"


@given(
    confidence=st.one_of(
        st.floats(min_value=-1_000.0, max_value=-0.0001, allow_nan=False),
        st.floats(min_value=1.0001, max_value=1_000.0, allow_nan=False),
    )
)
def test_evidence_rejects_confidence_outside_unit_interval(
    confidence: float,
) -> None:
    with pytest.raises(ValidationError):
        Evidence(
            source_type=EvidenceSourceType.PROVIDER,
            source_ref="provider:list",
            collector="provider-probe",
            collector_version="0.1.0",
            observation_status=ObservationStatus.UNKNOWN,
            confidence=confidence,
            payload_sha256="0" * 64,
        )


@pytest.mark.parametrize("payload_hash", ["", "0" * 63, "g" * 64])
def test_evidence_rejects_invalid_payload_hash(payload_hash: str) -> None:
    with pytest.raises(ValidationError):
        Evidence(
            source_type=EvidenceSourceType.SOURCE_CODE,
            source_ref="src/example.py",
            collector="source-reader",
            collector_version="0.1.0",
            observation_status=ObservationStatus.INFERRED,
            confidence=0.5,
            payload_sha256=payload_hash,
        )


def test_asset_rejects_observation_range_reversal() -> None:
    first_seen = datetime.now(UTC)

    with pytest.raises(ValidationError):
        CryptographicAsset(
            project_id=UUID(int=1),
            asset_type=AssetType.PROTOCOL,
            name="TLS",
            observation_status=ObservationStatus.OBSERVED,
            first_seen_at=first_seen,
            last_seen_at=first_seen - timedelta(seconds=1),
        )


def test_finding_contains_rule_version_and_factors() -> None:
    evidence_id = UUID(int=2)
    finding = Finding(
        project_id=UUID(int=1),
        asset_id=UUID(int=3),
        rule_id="migration.legacy-kex",
        rule_version="2026.12",
        observation_status=ObservationStatus.INFERRED,
        summary="Legacy key exchange may require migration review.",
        evidence_ids=(evidence_id,),
        factors=(
            FindingFactor(
                code="provider_support_unknown",
                description="The provider capability was not established.",
                evidence_ids=(evidence_id,),
            ),
        ),
    )

    assert finding.rule_version == "2026.12"
    assert finding.factors[0].code == "provider_support_unknown"


def test_provider_capability_records_verified_evidence_reference() -> None:
    evidence_id = UUID(int=4)
    capability = ProviderCapability(
        name="example-provider",
        version="1.0",
        supported_algorithms=("AES-256-GCM",),
        evidence_id=evidence_id,
    )

    assert capability.supported_algorithms == ("AES-256-GCM",)
    assert capability.evidence_id == evidence_id


def test_scan_rejects_completion_before_start() -> None:
    started_at = datetime.now(UTC)

    with pytest.raises(ValidationError):
        Scan(
            project_id=UUID(int=1),
            status=ScanStatus.RUNNING,
            started_at=started_at,
            completed_at=started_at - timedelta(seconds=1),
        )


@pytest.mark.parametrize(
    "private_key_field",
    ("private_key", "private_key_pem", "key_material"),
)
def test_domain_models_reject_private_key_fields(private_key_field: str) -> None:
    values = {
        "project_id": UUID(int=1),
        "asset_type": AssetType.KEY,
        "name": "Public key metadata",
        "observation_status": ObservationStatus.OBSERVED,
        private_key_field: "not-accepted",
    }

    with pytest.raises(ValidationError):
        CryptographicAsset.model_validate(values)
