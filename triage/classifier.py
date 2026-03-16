"""ESI v4 decision tree classifier.

Four decision points, evaluated top-down:
  A. Does the patient require an immediate life-saving intervention?  -> ESI-1
  B. Is this a high-risk situation, or confused/lethargic/disoriented? -> ESI-2
  C. How many resources will this patient need?
       >= 2 -> ESI-3 (then check vitals; abnormal pushes to ESI-2)
       1    -> ESI-4
       0    -> ESI-5
"""

from triage import esi
from triage.models import ConsciousnessLevel, Patient, TriageResult


def _is_life_threat(p: Patient) -> bool:
    complaint = p.chief_complaint.strip().lower()
    if complaint in esi.LIFE_THREAT_COMPLAINTS:
        return True
    if p.vitals.consciousness == ConsciousnessLevel.UNRESPONSIVE:
        return True
    if p.vitals.spo2 < 85:
        return True
    if p.vitals.systolic_bp < 70:
        return True
    return False


def _is_high_risk(p: Patient) -> bool:
    complaint = p.chief_complaint.strip().lower()
    if complaint in esi.HIGH_RISK_COMPLAINTS:
        return True
    if p.vitals.consciousness in (
        ConsciousnessLevel.VOICE,
        ConsciousnessLevel.PAIN,
    ):
        return True
    return False


def _danger_zone_vitals(p: Patient) -> bool:
    z = esi.PAEDIATRIC_DANGER_ZONE if p.is_paediatric else esi.ADULT_DANGER_ZONE
    v = p.vitals
    return (
        v.heart_rate > z["heart_rate_max"]
        or v.respiratory_rate > z["respiratory_rate_max"]
        or v.spo2 < z["spo2_min"]
        or v.systolic_bp < z["systolic_bp_min"]
        or v.temperature_c > z["temperature_c_max"]
    )


def _predict_resources(p: Patient) -> int:
    """Heuristic: predict number of ED resources by keyword.

    A 'resource' under ESI is something like an X-ray, ECG, IV fluids, or a
    specialist consult. Prescriptions and physical exam are not counted.
    """
    text = p.chief_complaint.lower()
    resources = 0
    if any(k in text for k in ("chest", "cardiac", "palpitation")):
        resources += 2     # ECG + cardiac enzymes
    if any(k in text for k in ("fracture", "trauma", "fall", "injury")):
        resources += 2     # X-ray + possibly CT
    if any(k in text for k in ("abdominal", "pelvic")):
        resources += 2     # ultrasound + bloods
    if any(k in text for k in ("vomiting", "diarrhoea", "dehydration")):
        resources += 1     # IV fluids
    if "laceration" in text:
        resources += 1     # suturing kit
    if "headache" in text and "thunderclap" in text:
        resources += 2     # CT brain + neuro consult
    if resources == 0 and "fever" in text:
        resources = 1
    return resources


def classify(patient: Patient) -> TriageResult:
    if _is_life_threat(patient):
        return TriageResult(
            patient_id=patient.patient_id,
            esi_level=esi.ESI_RESUSCITATION,
            reason="Life-threatening presentation — immediate intervention required.",
            resources_predicted=99,
            requires_immediate_intervention=True,
        )

    if _is_high_risk(patient):
        return TriageResult(
            patient_id=patient.patient_id,
            esi_level=esi.ESI_EMERGENT,
            reason="High-risk situation per ESI decision point B.",
            resources_predicted=_predict_resources(patient),
            requires_immediate_intervention=False,
        )

    predicted = _predict_resources(patient)
    if predicted >= 2:
        level = esi.ESI_URGENT
        reason = f"Multiple resources expected ({predicted})."
        if _danger_zone_vitals(patient):
            level = esi.ESI_EMERGENT
            reason = "Multiple resources + danger-zone vitals — upgraded to ESI-2."
    elif predicted == 1:
        level = esi.ESI_LESS_URGENT
        reason = "One resource expected."
    else:
        level = esi.ESI_NON_URGENT
        reason = "No ED resources expected — outpatient appropriate."

    return TriageResult(
        patient_id=patient.patient_id,
        esi_level=level,
        reason=reason,
        resources_predicted=predicted,
        requires_immediate_intervention=False,
    )
