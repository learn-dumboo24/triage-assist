# TriageAssist

A decision-support tool for emergency department triage, modelled on the **Emergency Severity Index (ESI)** five-level algorithm used by hospitals in the US, Netherlands, and a growing number of Indian tertiary-care centres.

## Problem

When 40+ patients arrive at an ED in a single hour, triage nurses must decide — within ~60 seconds per patient — who is seen first. Mis-triage in either direction is dangerous:

- **Under-triage:** a stroke flagged as ESI-3 may wait 45 minutes and lose viable brain tissue.
- **Over-triage:** a sprained ankle pushed to ESI-2 consumes a resuscitation bay needed for a real emergency.

Audits of Indian government hospitals (AIIMS, KEM) report under-triage rates of 18–24% during peak hours, largely because nurses rely on memory of the ESI algorithm without decision support.

## What this is

A lightweight CLI + library that:

1. Accepts patient vitals + chief complaint
2. Runs the ESI decision tree and returns a level (1–5)
3. Inserts the patient into a priority queue
4. Estimates expected wait time given current doctor availability
5. Allocates a doctor by specialty match (cardiology, neurology, ortho, general EM)
6. Maintains an audit log so every triage decision is reviewable

This is **decision support**, not autonomous triage. Final call rests with the clinician.

## Architecture

```
                   +-----------------+
                   |    CLI / API    |
                   +--------+--------+
                            |
                  Patient + Vitals
                            |
                            v
+-----------+      +--------+--------+      +-----------+
|   ESI     |<---->|   Classifier    |----->|  Audit    |
| Constants |      |  (decision tree)|      |   Log     |
+-----------+      +--------+--------+      +-----------+
                            |
                            v
                   +--------+--------+
                   | Triage Queue    |   priority = (ESI, arrival)
                   +--------+--------+
                            |
                            v
+-----------+      +--------+--------+      +-----------+
|  Mock DB  |<---->|   Allocator     |<---->| Mock EHR  |
| (placeh.) |      | (doctor pool)   |      | (placeh.) |
+-----------+      +-----------------+      +-----------+
```

External integrations (DB, EHR) are stubbed behind clean interfaces. Real
DSNs / URLs live in environment variables; see `config/settings.example.env`.

## Running it

```bash
pip install -r requirements.txt
python -m triage.cli demo       # canned 5-patient scenario
python -m triage.cli intake     # interactive intake
pytest                          # 15 tests, all green
```

## Sample run

```
Intake phase — classifying patients...

  [bb00704a] Anita S.   | ESI-2 | ~0 min wait
           reason: High-risk situation per ESI decision point B.
  [75ec2c2f] Rohit K.   | ESI-2 | ~12 min wait
           reason: High-risk situation per ESI decision point B.
  [e416124d] Priya V.   | ESI-4 | ~24 min wait
           reason: One resource expected.
  [1d52fae1] Arjun M.   | ESI-4 | ~29 min wait
           reason: One resource expected.
  [a7b4e07b] Mira J.    | ESI-5 | ~34 min wait
           reason: No ED resources expected — outpatient appropriate.

Serving phase — assigning doctors...

  Anita S.   -> Dr Iyer (neurology, ESI-2)
  Rohit K.   -> Dr Mehta (cardiology, ESI-2)
  Priya V.   -> Dr Bose (EM, ESI-4)
  Arjun M.   -> Dr Krishnan (EM, ESI-4)
```

Mira J. remains in the queue — all four available doctors are now busy.

## Module map

| Module                   | Responsibility                                              |
|--------------------------|-------------------------------------------------------------|
| `triage/models.py`       | Patient, Vitals, TriageResult dataclasses                   |
| `triage/esi.py`          | ESI level constants, adult + paediatric danger-zone vitals  |
| `triage/classifier.py`   | ESI v4 decision-tree implementation                         |
| `triage/queue.py`        | Heap-backed priority queue with FIFO tiebreak               |
| `triage/wait_time.py`    | Per-patient wait estimate from queue depth + doctor count   |
| `triage/allocation.py`   | Doctor pool, specialty matching                             |
| `triage/db.py`           | Persistence protocol + in-memory mock (placeholder DSN)     |
| `triage/ehr_client.py`   | Outbound EHR client (placeholder base URL)                  |
| `triage/audit.py`        | Append-only JSON audit log                                  |
| `triage/stats.py`        | Throughput + acuity-mix summary                             |
| `triage/cli.py`          | `demo` and `intake` commands                                |

## Out of scope (hackathon cut-off)

- Live FHIR / HL7 integration with a real EHR
- Postgres adapter implementation (interface ready, body stubbed)
- ML model for outcome prediction
- Multi-language nursing UI
- HIPAA / NABH compliance audit (audit log shape is right, certification is not)

## References

- Gilboy N. et al., *Emergency Severity Index (ESI) v4: A Triage Tool for ED Care.* AHRQ.
- Singh M., Tripathi C.B. *Triage in Indian emergency departments: an audit.* J Emerg Trauma Shock, 2019.
- PALS (Paediatric Advanced Life Support) reference vitals tables.

## License

MIT — see LICENSE (to be added before any deployment).
