"""Doctor pool and assignment.

A doctor has a specialty and an availability flag. When a patient is pulled
from the queue, we try to match by specialty; if no specialist is free, we
fall back to the first available generalist (specialty == 'EM').
"""

from dataclasses import dataclass, field
from typing import Optional

from triage import esi
from triage.models import Patient, TriageResult
from triage.queue import TriageQueue


SPECIALTY_BY_KEYWORD = {
    "chest": "cardiology",
    "cardiac": "cardiology",
    "palpitation": "cardiology",
    "stroke": "neurology",
    "seizure": "neurology",
    "headache": "neurology",
    "fracture": "orthopaedics",
    "trauma": "orthopaedics",
    "abdominal": "general surgery",
    "labour": "obstetrics",
    "pregnancy": "obstetrics",
    "suicidal": "psychiatry",
}


def required_specialty(patient: Patient) -> str:
    text = patient.chief_complaint.lower()
    for keyword, specialty in SPECIALTY_BY_KEYWORD.items():
        if keyword in text:
            return specialty
    return "EM"  # emergency medicine generalist


@dataclass
class Doctor:
    doctor_id: str
    name: str
    specialty: str
    available: bool = True
    active_patient_id: Optional[str] = None


@dataclass
class DoctorPool:
    doctors: list[Doctor] = field(default_factory=list)

    def add(self, doctor: Doctor) -> None:
        self.doctors.append(doctor)

    def available_count(self) -> int:
        return sum(1 for d in self.doctors if d.available)

    def assign(self, patient: Patient) -> Optional[Doctor]:
        needed = required_specialty(patient)
        # First-pass: exact specialty match.
        for d in self.doctors:
            if d.available and d.specialty == needed:
                d.available = False
                d.active_patient_id = patient.patient_id
                return d
        # Second-pass: any EM generalist.
        for d in self.doctors:
            if d.available and d.specialty == "EM":
                d.available = False
                d.active_patient_id = patient.patient_id
                return d
        return None

    def release(self, doctor_id: str) -> None:
        for d in self.doctors:
            if d.doctor_id == doctor_id:
                d.available = True
                d.active_patient_id = None
                return


def serve_next(queue: TriageQueue, pool: DoctorPool) -> Optional[tuple[Patient, TriageResult, Doctor]]:
    """Pull the highest-priority patient that can currently be assigned."""
    if pool.available_count() == 0:
        return None
    entry = queue.peek()
    if entry is None:
        return None
    doctor = pool.assign(entry.patient)
    if doctor is None:
        # No matching doctor; leave patient in queue for now.
        return None
    queue.pop()
    return entry.patient, entry.result, doctor
