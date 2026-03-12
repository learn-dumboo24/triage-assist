"""ESI v4 constants — thresholds, danger-zone vitals, life-threat patterns.

Source: Gilboy N. et al., ESI v4 implementation handbook, AHRQ.
Paediatric thresholds adapted from PALS reference ranges.
"""

from typing import Final


# ESI levels — lower number = higher acuity
ESI_RESUSCITATION: Final = 1   # life-threat, immediate intervention
ESI_EMERGENT: Final = 2        # high-risk, time-critical
ESI_URGENT: Final = 3          # stable, multiple resources expected
ESI_LESS_URGENT: Final = 4     # one resource expected
ESI_NON_URGENT: Final = 5      # no resources expected

ESI_LEVELS = (
    ESI_RESUSCITATION,
    ESI_EMERGENT,
    ESI_URGENT,
    ESI_LESS_URGENT,
    ESI_NON_URGENT,
)


# Adult danger-zone vitals — any one triggers ESI-2 consideration
ADULT_DANGER_ZONE = {
    "heart_rate_max": 100,
    "respiratory_rate_max": 20,
    "spo2_min": 92,
    "systolic_bp_min": 90,
    "temperature_c_max": 39.0,
}


# Paediatric danger-zone vitals (age < 12). Roughly PALS upper-limit guidance.
PAEDIATRIC_DANGER_ZONE = {
    "heart_rate_max": 140,
    "respiratory_rate_max": 30,
    "spo2_min": 94,
    "systolic_bp_min": 70,
    "temperature_c_max": 38.5,
}


# Chief complaints that bypass the decision tree and route directly to ESI-1.
LIFE_THREAT_COMPLAINTS = frozenset({
    "cardiac arrest",
    "respiratory arrest",
    "unresponsive",
    "active seizure",
    "severe respiratory distress",
    "anaphylaxis with airway compromise",
    "major trauma with hypotension",
})


# Complaints that warrant high-risk ESI-2 even with normal vitals.
HIGH_RISK_COMPLAINTS = frozenset({
    "chest pain with diaphoresis",
    "stroke symptoms",
    "suicidal ideation with plan",
    "sepsis criteria",
    "altered mental status",
    "severe pain",  # pain score >= 7/10
    "active labour",
})
