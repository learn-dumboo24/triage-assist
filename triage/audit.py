"""Audit trail for every triage decision.

Regulators (NABH in India, Joint Commission elsewhere) require ED triage
decisions to be reviewable for at least 5 years. This module writes one
structured log line per decision; in production it should feed an
append-only sink like Kafka or an immutable S3 bucket.
"""

import json
import logging
import os
from dataclasses import asdict
from datetime import datetime, timezone
from typing import Optional

from triage.models import Patient, TriageResult


_LOG_PATH = os.environ.get("TRIAGE_AUDIT_PATH", "audit.log")


def _build_logger() -> logging.Logger:
    logger = logging.getLogger("triage.audit")
    if logger.handlers:
        return logger
    logger.setLevel(logging.INFO)
    handler = logging.FileHandler(_LOG_PATH)
    handler.setFormatter(logging.Formatter("%(message)s"))
    logger.addHandler(handler)
    logger.propagate = False
    return logger


_logger = _build_logger()


def record_decision(
    patient: Patient,
    result: TriageResult,
    decided_by: str = "system",
    override_reason: Optional[str] = None,
) -> None:
    event = {
        "event": "triage_decision",
        "ts": datetime.now(timezone.utc).isoformat(),
        "decided_by": decided_by,
        "patient": {
            "id": patient.patient_id,
            "age_years": patient.age_years,
            "sex": patient.sex.value,
            "chief_complaint": patient.chief_complaint,
        },
        "vitals": asdict(patient.vitals) | {
            "consciousness": patient.vitals.consciousness.value,
        },
        "result": {
            "esi_level": result.esi_level,
            "reason": result.reason,
            "resources_predicted": result.resources_predicted,
            "immediate": result.requires_immediate_intervention,
        },
        "override_reason": override_reason,
    }
    # Vitals dict already contains consciousness as enum; replace with .value.
    event["vitals"]["consciousness"] = patient.vitals.consciousness.value
    _logger.info(json.dumps(event, default=str))
