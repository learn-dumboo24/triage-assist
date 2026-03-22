"""Shared pytest fixtures."""

import pytest

from triage.models import ConsciousnessLevel, Patient, Sex, Vitals


def _normal_vitals() -> Vitals:
    return Vitals(
        heart_rate=78,
        respiratory_rate=16,
        systolic_bp=120,
        spo2=98,
        temperature_c=36.8,
        consciousness=ConsciousnessLevel.ALERT,
    )


@pytest.fixture
def healthy_adult() -> Patient:
    return Patient(
        name="Test Patient",
        age_years=34,
        sex=Sex.FEMALE,
        chief_complaint="medication refill",
        vitals=_normal_vitals(),
    )


@pytest.fixture
def normal_vitals() -> Vitals:
    return _normal_vitals()
