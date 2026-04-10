"""Expected wait time given queue state and bed/doctor availability.

Simplistic Little's-law-flavoured model. Real EDs use far more sophisticated
queueing simulations; this is for hackathon decision support only.
"""

from triage import esi
from triage.queue import TriageQueue


# Empirical mean service times per ESI level, in minutes.
# Numbers below are rough estimates from published Indian tertiary-care audits.
SERVICE_MINUTES = {
    esi.ESI_RESUSCITATION: 90,
    esi.ESI_EMERGENT: 60,
    esi.ESI_URGENT: 40,
    esi.ESI_LESS_URGENT: 25,
    esi.ESI_NON_URGENT: 15,
}


def estimate_wait_minutes(
    queue: TriageQueue,
    patient_id: str,
    doctors_available: int,
) -> int:
    """Estimate wait until this patient is seen.

    Assumes doctors are interchangeable and pick from the head of the queue.
    Returns -1 if the patient is not in the queue.
    """
    if doctors_available <= 0:
        return -1
    target = queue.find(patient_id)
    if target is None:
        return -1

    target_level = target.result.esi_level
    target_arrival = target.patient.arrival_time

    # Patients ahead = strictly higher priority, OR same level + earlier arrival.
    ahead = [
        e for e in queue
        if e.patient.patient_id != patient_id
        and (
            e.result.esi_level < target_level
            or (
                e.result.esi_level == target_level
                and e.patient.arrival_time < target_arrival
            )
        )
    ]

    total_service_minutes = sum(SERVICE_MINUTES[e.result.esi_level] for e in ahead)
    # Parallelise across available doctors.
    return total_service_minutes // doctors_available
