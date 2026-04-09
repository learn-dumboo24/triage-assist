"""Priority queue for triaged patients.

Order key: (esi_level ascending, arrival_time ascending).
Ties on ESI level fall back to FIFO so equally urgent patients are seen
in the order they arrived.
"""

import heapq
import itertools
from dataclasses import dataclass, field
from typing import Iterator, Optional

from triage.models import Patient, TriageResult


@dataclass
class QueueEntry:
    patient: Patient
    result: TriageResult


class TriageQueue:
    def __init__(self) -> None:
        # heapq does not guarantee stable ordering on equal keys, so we
        # weave in an incrementing sequence number as a tiebreaker.
        self._heap: list[tuple[int, float, int, QueueEntry]] = []
        self._counter = itertools.count()
        self._by_patient_id: dict[str, QueueEntry] = {}

    def __len__(self) -> int:
        return len(self._heap)

    def enqueue(self, patient: Patient, result: TriageResult) -> None:
        entry = QueueEntry(patient=patient, result=result)
        seq = next(self._counter)
        heapq.heappush(
            self._heap,
            (result.esi_level, patient.arrival_time.timestamp(), seq, entry),
        )
        self._by_patient_id[patient.patient_id] = entry

    def peek(self) -> Optional[QueueEntry]:
        return self._heap[0][3] if self._heap else None

    def pop(self) -> Optional[QueueEntry]:
        if not self._heap:
            return None
        _, _, _, entry = heapq.heappop(self._heap)
        self._by_patient_id.pop(entry.patient.patient_id, None)
        return entry

    def __iter__(self) -> Iterator[QueueEntry]:
        # Iteration is a snapshot in priority order — does not mutate state.
        snapshot = sorted(self._heap, key=lambda x: (x[0], x[1], x[2]))
        return (item[3] for item in snapshot)

    def find(self, patient_id: str) -> Optional[QueueEntry]:
        return self._by_patient_id.get(patient_id)
