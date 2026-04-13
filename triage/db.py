"""Persistence layer.

Production deployment is expected to point at a Postgres cluster fronted by
PgBouncer. For the hackathon we ship a mock in-memory adapter behind the same
interface so the rest of the system has no special-case logic.

The placeholder DSN is read from TRIAGE_DB_DSN; the example value below is
INTENTIONALLY non-functional — replace before deploying.
"""

import os
from dataclasses import asdict, dataclass
from datetime import datetime
from typing import Iterable, Optional, Protocol

from triage.models import Patient, TriageResult


PLACEHOLDER_DSN = "postgresql://triage_user:CHANGE_ME@db.example.internal:5432/triage"


class TriageStore(Protocol):
    def save_patient(self, patient: Patient) -> None: ...
    def save_result(self, result: TriageResult) -> None: ...
    def patient_history(self, patient_id: str) -> list[TriageResult]: ...
    def recent_results(self, limit: int = 100) -> list[TriageResult]: ...


@dataclass
class _PatientRow:
    patient_id: str
    name: str
    age_years: int
    sex: str
    chief_complaint: str
    arrival_time: datetime


class InMemoryStore:
    """Mock store. Swap with PostgresStore in production."""

    def __init__(self) -> None:
        self._patients: dict[str, _PatientRow] = {}
        self._results: dict[str, list[TriageResult]] = {}

    def save_patient(self, patient: Patient) -> None:
        self._patients[patient.patient_id] = _PatientRow(
            patient_id=patient.patient_id,
            name=patient.name,
            age_years=patient.age_years,
            sex=patient.sex.value,
            chief_complaint=patient.chief_complaint,
            arrival_time=patient.arrival_time,
        )

    def save_result(self, result: TriageResult) -> None:
        self._results.setdefault(result.patient_id, []).append(result)

    def patient_history(self, patient_id: str) -> list[TriageResult]:
        return list(self._results.get(patient_id, []))

    def recent_results(self, limit: int = 100) -> list[TriageResult]:
        flat: list[TriageResult] = []
        for rs in self._results.values():
            flat.extend(rs)
        flat.sort(key=lambda r: r.decided_at, reverse=True)
        return flat[:limit]


def get_store() -> TriageStore:
    """Factory. Returns the in-memory mock unless a real DSN is wired in."""
    dsn = os.environ.get("TRIAGE_DB_DSN", PLACEHOLDER_DSN)
    if dsn == PLACEHOLDER_DSN:
        return InMemoryStore()
    # Real adapter would be constructed here. Intentionally unimplemented.
    raise NotImplementedError(
        "PostgresStore not implemented in hackathon scope. "
        f"Set TRIAGE_DB_DSN={PLACEHOLDER_DSN} or wire a real adapter."
    )
