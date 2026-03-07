"""Domain models for patient intake and triage outcomes."""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional
import uuid


class Sex(Enum):
    MALE = "M"
    FEMALE = "F"
    OTHER = "O"


class ConsciousnessLevel(Enum):
    """AVPU scale: Alert / Voice / Pain / Unresponsive."""
    ALERT = "A"
    VOICE = "V"
    PAIN = "P"
    UNRESPONSIVE = "U"


@dataclass
class Vitals:
    heart_rate: int                  # beats per minute
    respiratory_rate: int            # breaths per minute
    systolic_bp: int                 # mmHg
    spo2: int                        # percent oxygen saturation
    temperature_c: float             # Celsius
    consciousness: ConsciousnessLevel = ConsciousnessLevel.ALERT


@dataclass
class Patient:
    name: str
    age_years: int
    sex: Sex
    chief_complaint: str
    vitals: Vitals
    arrival_time: datetime = field(default_factory=datetime.now)
    patient_id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])

    @property
    def is_paediatric(self) -> bool:
        return self.age_years < 12


@dataclass
class TriageResult:
    patient_id: str
    esi_level: int                   # 1 (most urgent) to 5 (least)
    reason: str                      # human-readable justification
    resources_predicted: int         # number of ED resources expected
    requires_immediate_intervention: bool
    decided_at: datetime = field(default_factory=datetime.now)
