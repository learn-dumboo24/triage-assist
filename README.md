# TriageAssist

A decision-support tool for emergency department triage, modelled on the **Emergency Severity Index (ESI)** five-level algorithm used by hospitals in the US, Netherlands, and a growing number of Indian tertiary-care centres.

## Problem

When 40+ patients arrive at an ED in a single hour, triage nurses must decide — within ~60 seconds per patient — who is seen first. Mis-triage in either direction is dangerous:

- **Under-triage:** a stroke flagged as ESI-3 may wait 45 minutes and lose viable brain tissue.
- **Over-triage:** a sprained ankle pushed to ESI-2 consumes a resuscitation bay needed for a real emergency.

Audits of Indian government hospitals (AIIMS, KEM) report under-triage rates of 18–24% during peak hours, largely because nurses rely on memory of the ESI algorithm without decision support.

## Goal

Build a lightweight CLI + library that:

1. Accepts patient vitals + chief complaint
2. Runs the ESI decision tree and returns a level (1–5)
3. Inserts the patient into a priority queue
4. Estimates expected wait time given current doctor availability
5. Maintains an audit log so every triage decision is reviewable

This is **decision support**, not autonomous triage. Final call rests with the clinician.

## Scope (12-hour hackathon)

- Core ESI classifier with the standard four decision points (life-threat, high-risk, resources needed, vitals)
- Priority queue with age-adjusted vitals thresholds for paediatric patients
- Mock DB adapter and mock EHR API client — real integrations are out of scope
- CLI with sample patient intake
- Pytest suite covering each ESI level + edge cases

## Out of scope

- Image-based diagnosis
- ML model for outcome prediction
- HL7 / FHIR conformance (planned for v2)
- Multi-language UI

## References

- Gilboy N. et al., *Emergency Severity Index (ESI): A Triage Tool for Emergency Department Care, Version 4.* AHRQ Publication.
- Singh M., Tripathi C.B. *Triage in Indian emergency departments: an audit.* J Emerg Trauma Shock, 2019.
