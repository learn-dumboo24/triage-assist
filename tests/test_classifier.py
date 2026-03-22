"""Coverage for each ESI level + the upgrade paths."""

from dataclasses import replace

from triage import esi
from triage.classifier import classify
from triage.models import ConsciousnessLevel, Patient, Sex, Vitals


def test_unresponsive_routes_to_esi_1(healthy_adult):
    p = replace(
        healthy_adult,
        vitals=replace(healthy_adult.vitals, consciousness=ConsciousnessLevel.UNRESPONSIVE),
    )
    assert classify(p).esi_level == esi.ESI_RESUSCITATION


def test_cardiac_arrest_complaint_routes_to_esi_1(healthy_adult):
    p = replace(healthy_adult, chief_complaint="cardiac arrest")
    assert classify(p).esi_level == esi.ESI_RESUSCITATION


def test_stroke_symptoms_route_to_esi_2(healthy_adult):
    p = replace(healthy_adult, chief_complaint="stroke symptoms")
    assert classify(p).esi_level == esi.ESI_EMERGENT


def test_chest_pain_with_danger_vitals_upgrades_to_esi_2(healthy_adult):
    p = replace(
        healthy_adult,
        chief_complaint="chest pain — non-radiating",
        vitals=replace(healthy_adult.vitals, heart_rate=125, spo2=90),
    )
    result = classify(p)
    assert result.esi_level == esi.ESI_EMERGENT
    assert "danger-zone" in result.reason


def test_abdominal_pain_normal_vitals_is_esi_3(healthy_adult):
    p = replace(healthy_adult, chief_complaint="abdominal pain right lower quadrant")
    assert classify(p).esi_level == esi.ESI_URGENT


def test_simple_laceration_is_esi_4(healthy_adult):
    p = replace(healthy_adult, chief_complaint="laceration on left thumb")
    assert classify(p).esi_level == esi.ESI_LESS_URGENT


def test_medication_refill_is_esi_5(healthy_adult):
    assert classify(healthy_adult).esi_level == esi.ESI_NON_URGENT
