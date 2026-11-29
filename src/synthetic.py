"""Reusable deterministic generator for VCU synthetic demonstration records."""

import random
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

from src.alerts import evaluate_checkin, load_rules
from src.storage import (
    CHECKIN_COLUMNS,
    CONSENT_COLUMNS,
    PATIENT_COLUMNS,
)


FIRST = [
    "Asha", "Ravi", "Meena", "Kiran", "Suresh", "Lakshmi", "Arjun",
    "Divya", "Mohan", "Priya", "Rahul", "Sunita", "Vikram", "Anita", "Girish",
]
LAST = ["K.", "R.", "S.", "N.", "M.", "P."]
PATTERNS = (
    ["steady"] * 14
    + ["missed"] * 5
    + ["lows"] * 4
    + ["skips"] * 4
    + ["wound"] * 3
)


def generate_synthetic_data(today=None, seed=42):
    """Return (patients, checkins, consents) DataFrames without writing files."""
    today = today or date.today()
    rng = random.Random(seed)

    project_dir = Path(__file__).resolve().parents[1]
    rules = load_rules(str(project_dir / "rules" / "conditions.json"))
    symptom_text = {
        rule["id"]: rule["symptom"]
        for rule in rules["rules"]
        if rule["type"] == "symptom"
    }

    patterns = PATTERNS.copy()
    rng.shuffle(patterns)

    patients = []
    checkins = []
    consents = []

    for i, pattern in enumerate(patterns, start=1):
        patient_id = f"SYN{i:03d}"
        n_days = rng.randint(3, 8)
        discharge = today - timedelta(days=n_days)

        patients.append({
            "Patient ID": patient_id,
            "Patient Name": f"{rng.choice(FIRST)} {rng.choice(LAST)} (synthetic)",
            "Age": rng.randint(55, 85),
            "Diabetes Type": rng.choice(["Type 2", "Type 2", "Type 1"]),
            "Discharge Date": discharge.isoformat(),
            "Hospital": "Synthetic Hospital",
            "Recovery notes": "Synthetic record for demo",
        })
        consents.append({
            "Patient ID": patient_id,
            "Consent": rng.choice(["yes", "no"]),
        })

        last_day = (
            today - timedelta(days=rng.choice([2, 3, 4, 5]))
            if pattern == "missed"
            else today
        )

        for day_offset in range(1, n_days + 1):
            checkin_date = discharge + timedelta(days=day_offset)
            if checkin_date > last_day:
                continue

            glucose = rng.randint(90, 160)
            took_medicines = "Yes"
            symptoms = []
            recent = (today - checkin_date).days <= 1

            if pattern == "lows" and recent:
                glucose = rng.randint(48, 66)
            if pattern == "skips" and recent:
                took_medicines = rng.choice(["No", "Partly"])
            if pattern == "wound" and recent:
                symptoms = [symptom_text["S5"]]
                if rng.random() < 0.5:
                    symptoms.append(symptom_text["S4"])

            status, triggered = evaluate_checkin({
                "glucose": glucose,
                "took_medicines": took_medicines,
                "symptoms": symptoms,
            }, rules)

            checkins.append({
                "Patient ID": patient_id,
                "Date": checkin_date.isoformat(),
                "Glucose": glucose,
                "Took medicines": took_medicines,
                "Symptoms": "; ".join(symptoms),
                "Status": status,
                "Reasons": " | ".join(rule["message"] for rule in triggered),
            })

    return (
        pd.DataFrame(patients, columns=PATIENT_COLUMNS),
        pd.DataFrame(checkins, columns=CHECKIN_COLUMNS),
        pd.DataFrame(consents, columns=CONSENT_COLUMNS),
    )
