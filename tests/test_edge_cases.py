"""Edge cases that real audits care about — paediatric ranges, borderline vitals."""

from dataclasses import replace

from triage import esi
from triage.classifier import classify
from triage.models import ConsciousnessLevel, Patient, Sex, Vitals


def _paediatric(complaint: str, vitals: Vitals) -> Patient:
    return Patient(
        name="Test child",
        age_years=6,
        sex=Sex.MALE,
        chief_complaint=complaint,
        vitals=vitals,
    )


def test_paediatric_tachycardia_is_not_adult_tachycardia():
    # HR 120 is normal for a 6-year-old, abnormal for an adult.
    vitals = Vitals(heart_rate=120, respiratory_rate=22, systolic_bp=95, spo2=98, temperature_c=37.0)
    child = _paediatric("abdominal pain right lower quadrant", vitals)
    # Should stay at ESI-3, not upgraded to ESI-2 by adult HR threshold.
    assert classify(child).esi_level == esi.ESI_URGENT


def test_paediatric_genuine_danger_zone_upgrades():
    # HR 160 IS in the paediatric danger zone.
    vitals = Vitals(heart_rate=160, respiratory_rate=34, systolic_bp=80, spo2=93, temperature_c=39.2)
    child = _paediatric("abdominal pain right lower quadrant", vitals)
    assert classify(child).esi_level == esi.ESI_EMERGENT


def test_extreme_hypoxia_overrides_complaint():
    # SpO2 below 85 forces ESI-1 even if the complaint is benign.
    p = Patient(
        name="Adult",
        age_years=40,
        sex=Sex.MALE,
        chief_complaint="cough for two days",
        vitals=Vitals(heart_rate=110, respiratory_rate=28, systolic_bp=110, spo2=80, temperature_c=37.5),
    )
    assert classify(p).esi_level == esi.ESI_RESUSCITATION


def test_voice_responsive_consciousness_is_high_risk():
    p = Patient(
        name="Adult",
        age_years=55,
        sex=Sex.FEMALE,
        chief_complaint="fall at home",
        vitals=Vitals(
            heart_rate=88,
            respiratory_rate=16,
            systolic_bp=120,
            spo2=97,
            temperature_c=36.9,
            consciousness=ConsciousnessLevel.VOICE,
        ),
    )
    assert classify(p).esi_level == esi.ESI_EMERGENT


def test_borderline_adult_hr_does_not_upgrade_alone():
    # HR exactly at the adult threshold should NOT cross into the danger zone.
    p = Patient(
        name="Adult",
        age_years=40,
        sex=Sex.MALE,
        chief_complaint="abdominal pain right lower quadrant",
        vitals=Vitals(heart_rate=100, respiratory_rate=18, systolic_bp=120, spo2=97, temperature_c=37.0),
    )
    assert classify(p).esi_level == esi.ESI_URGENT
