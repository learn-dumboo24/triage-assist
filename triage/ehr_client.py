"""Outbound client for the hospital EHR system.

In production this will speak FHIR R4 to the hospital's EHR (Epic / OpenMRS
/ Bahmni). For the hackathon it returns canned responses so the rest of the
pipeline is exercisable end-to-end.

Configuration:
  TRIAGE_EHR_BASE_URL  — base URL (default: placeholder below)
  TRIAGE_EHR_API_KEY   — bearer token (default: placeholder)
"""

import os
from dataclasses import dataclass
from typing import Optional


PLACEHOLDER_BASE_URL = "https://ehr.example.hospital/api/v1"
PLACEHOLDER_API_KEY = "REPLACE_WITH_REAL_TOKEN"


@dataclass
class AllergyRecord:
    substance: str
    severity: str          # "mild" | "moderate" | "severe"


@dataclass
class MedicationRecord:
    name: str
    dose: str
    started_on: str        # ISO date


@dataclass
class EHRSummary:
    patient_id: str
    known_allergies: list[AllergyRecord]
    active_medications: list[MedicationRecord]
    last_visit_summary: Optional[str]


class EHRClient:
    def __init__(self, base_url: Optional[str] = None, api_key: Optional[str] = None) -> None:
        self.base_url = base_url or os.environ.get("TRIAGE_EHR_BASE_URL", PLACEHOLDER_BASE_URL)
        self.api_key = api_key or os.environ.get("TRIAGE_EHR_API_KEY", PLACEHOLDER_API_KEY)

    @property
    def is_mock(self) -> bool:
        return self.base_url == PLACEHOLDER_BASE_URL

    def fetch_summary(self, patient_id: str) -> Optional[EHRSummary]:
        if self.is_mock:
            return self._mock_summary(patient_id)
        # Real HTTP call would live here.
        raise NotImplementedError(
            "Live EHR integration not part of hackathon scope. "
            f"Set TRIAGE_EHR_BASE_URL to override {PLACEHOLDER_BASE_URL}."
        )

    @staticmethod
    def _mock_summary(patient_id: str) -> EHRSummary:
        # Deterministic mock keyed on the last hex char of patient_id so
        # demo runs produce stable output.
        last_char = patient_id[-1].lower() if patient_id else "0"
        bucket = int(last_char, 16) if last_char in "0123456789abcdef" else 0

        if bucket % 3 == 0:
            allergies = [AllergyRecord("penicillin", "moderate")]
            meds = [MedicationRecord("amlodipine 5mg", "1 OD", "2024-08-12")]
            last_visit = "Routine BP follow-up, 6 weeks ago."
        elif bucket % 3 == 1:
            allergies = []
            meds = []
            last_visit = None
        else:
            allergies = [AllergyRecord("sulfa", "severe")]
            meds = [
                MedicationRecord("metformin 500mg", "1 BD", "2023-02-01"),
                MedicationRecord("atorvastatin 10mg", "1 OD", "2024-11-20"),
            ]
            last_visit = "Diabetic foot ulcer review, 3 months ago."

        return EHRSummary(
            patient_id=patient_id,
            known_allergies=allergies,
            active_medications=meds,
            last_visit_summary=last_visit,
        )
