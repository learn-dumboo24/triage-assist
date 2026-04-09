"""Queue ordering and FIFO tiebreaker."""

from dataclasses import replace
from datetime import datetime, timedelta

from triage.classifier import classify
from triage.queue import TriageQueue


def test_higher_acuity_pops_first(healthy_adult):
    q = TriageQueue()
    low = replace(healthy_adult, chief_complaint="medication refill")
    high = replace(healthy_adult, chief_complaint="stroke symptoms")
    q.enqueue(low, classify(low))
    q.enqueue(high, classify(high))
    assert q.pop().patient.chief_complaint == "stroke symptoms"


def test_same_acuity_is_fifo(healthy_adult):
    q = TriageQueue()
    first = replace(
        healthy_adult,
        chief_complaint="laceration on left thumb",
        arrival_time=datetime(2026, 4, 9, 10, 0, 0),
    )
    second = replace(
        healthy_adult,
        chief_complaint="laceration on right thumb",
        arrival_time=datetime(2026, 4, 9, 10, 5, 0),
    )
    q.enqueue(second, classify(second))   # enqueued out of arrival order
    q.enqueue(first, classify(first))
    assert q.pop().patient.arrival_time < datetime(2026, 4, 9, 10, 3)


def test_len_and_find(healthy_adult):
    q = TriageQueue()
    q.enqueue(healthy_adult, classify(healthy_adult))
    assert len(q) == 1
    assert q.find(healthy_adult.patient_id) is not None
