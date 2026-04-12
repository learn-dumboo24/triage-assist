"""Command-line entrypoint for live triage intake.

Usage:
    python -m triage.cli demo        # run a canned scenario
    python -m triage.cli intake      # interactive patient intake
"""

import argparse
import sys
from datetime import datetime, timedelta

from triage.allocation import Doctor, DoctorPool, serve_next
from triage.classifier import classify
from triage.models import ConsciousnessLevel, Patient, Sex, Vitals
from triage.queue import TriageQueue
from triage.wait_time import estimate_wait_minutes


def _seed_pool() -> DoctorPool:
    pool = DoctorPool()
    pool.add(Doctor("D01", "Dr Mehta",   "cardiology"))
    pool.add(Doctor("D02", "Dr Iyer",    "neurology"))
    pool.add(Doctor("D03", "Dr Kapoor",  "orthopaedics"))
    pool.add(Doctor("D04", "Dr Bose",    "EM"))
    pool.add(Doctor("D05", "Dr Krishnan","EM"))
    return pool


def _read_int(prompt: str, default: int) -> int:
    raw = input(f"{prompt} [{default}]: ").strip()
    return int(raw) if raw else default


def _read_float(prompt: str, default: float) -> float:
    raw = input(f"{prompt} [{default}]: ").strip()
    return float(raw) if raw else default


def _interactive_intake() -> Patient:
    print("=== Patient intake ===")
    name = input("Name: ").strip() or "Anonymous"
    age = _read_int("Age (years)", 30)
    sex_in = (input("Sex M/F/O [F]: ").strip() or "F").upper()
    complaint = input("Chief complaint: ").strip() or "general check"

    print("--- Vitals (press Enter to keep default) ---")
    hr = _read_int("Heart rate", 78)
    rr = _read_int("Respiratory rate", 16)
    sbp = _read_int("Systolic BP", 120)
    spo2 = _read_int("SpO2 %", 98)
    temp = _read_float("Temp C", 36.8)

    vitals = Vitals(
        heart_rate=hr,
        respiratory_rate=rr,
        systolic_bp=sbp,
        spo2=spo2,
        temperature_c=temp,
    )
    return Patient(
        name=name,
        age_years=age,
        sex=Sex(sex_in if sex_in in ("M", "F", "O") else "O"),
        chief_complaint=complaint,
        vitals=vitals,
    )


def _demo_patients() -> list[Patient]:
    base = datetime.now()
    return [
        Patient("Anita S.",  68, Sex.FEMALE, "stroke symptoms",
                Vitals(95, 22, 145, 96, 37.0), arrival_time=base),
        Patient("Rohit K.",  42, Sex.MALE,   "chest pain with diaphoresis",
                Vitals(110, 24, 105, 93, 37.4), arrival_time=base + timedelta(minutes=2)),
        Patient("Priya V.",  29, Sex.FEMALE, "laceration on left thumb",
                Vitals(80, 16, 118, 99, 36.9), arrival_time=base + timedelta(minutes=4)),
        Patient("Arjun M.",   7, Sex.MALE,   "fever",
                Vitals(120, 24, 95, 97, 38.7), arrival_time=base + timedelta(minutes=5)),
        Patient("Mira J.",   55, Sex.FEMALE, "medication refill",
                Vitals(72, 14, 122, 98, 36.7), arrival_time=base + timedelta(minutes=8)),
    ]


def _run_demo() -> None:
    queue = TriageQueue()
    pool = _seed_pool()

    print("Intake phase — classifying patients...\n")
    for p in _demo_patients():
        result = classify(p)
        queue.enqueue(p, result)
        wait = estimate_wait_minutes(queue, p.patient_id, pool.available_count())
        print(f"  [{p.patient_id}] {p.name:10s} | ESI-{result.esi_level} | ~{wait} min wait")
        print(f"           reason: {result.reason}")

    print("\nServing phase — assigning doctors...\n")
    while True:
        served = serve_next(queue, pool)
        if served is None:
            break
        patient, result, doctor = served
        print(f"  {patient.name:10s} -> {doctor.name} ({doctor.specialty}, ESI-{result.esi_level})")

    if len(queue) > 0:
        print(f"\n{len(queue)} patient(s) still waiting — no matching doctor free.")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="triage")
    parser.add_argument("command", choices=("demo", "intake"))
    args = parser.parse_args(argv)

    if args.command == "demo":
        _run_demo()
    else:
        patient = _interactive_intake()
        result = classify(patient)
        print(f"\nESI-{result.esi_level} — {result.reason}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
