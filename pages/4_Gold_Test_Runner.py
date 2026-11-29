
from pathlib import Path
import csv

import pandas as pd
import streamlit as st

from src.alerts import (
    evaluate_checkin,
    load_rules,
    missed_checkin_level,
)

from src.synthetic import generate_synthetic_data
from src.storage import save_synthetic_data


# Locate project files reliably
PROJECT_DIR = Path(__file__).resolve().parents[1]
CASES_FILE = PROJECT_DIR / "tests" / "gold_cases.csv"
RULES_FILE = PROJECT_DIR / "rules" / "conditions.json"


def run_validation():
    rules = load_rules(str(RULES_FILE))

    symptom_text = {
        rule["id"]: rule["symptom"]
        for rule in rules["rules"]
        if rule["type"] == "symptom"
    }

    results = []

    with open(CASES_FILE, newline="", encoding="utf-8") as file:
        cases = list(csv.DictReader(file))

    for case in cases:
        try:
            symptom_ids = [
                item for item in case["symptom_ids"].split(";") if item
            ]

            symptoms = [symptom_text[item] for item in symptom_ids]

            checkin = {
                "glucose": (
                    float(case["glucose"])
                    if case["glucose"]
                    else None
                ),
                "took_medicines": case["took_medicines"],
                "symptoms": symptoms,
            }

            actual, triggered = evaluate_checkin(checkin, rules)
            expected = case["expected_status"]

            passed = actual == expected

            results.append({
                "Test ID": case["case_id"],
                "Scenario": case["note"],
                "Expected": expected.upper(),
                "Actual": actual.upper(),
                "Result": "PASS" if passed else "FAIL",
                "Triggered rules": ", ".join(
                    rule["id"] for rule in triggered
                ) or "None",
            })

        except Exception as error:
            results.append({
                "Test ID": case["case_id"],
                "Scenario": case["note"],
                "Expected": case["expected_status"].upper(),
                "Actual": "ERROR",
                "Result": "FAIL",
                "Triggered rules": str(error),
            })

    missed_cases = [
        (0, "green"),
        (2, "amber"),
        (4, "red"),
    ]

    missed_details = []
    missed_passed = True

    for days, expected in missed_cases:
        actual = missed_checkin_level(days, rules)

        missed_details.append(f"{days} days: {actual.upper()}")

        if actual != expected:
            missed_passed = False

    results.append({
        "Test ID": "MISSED",
        "Scenario": "Missed-check-in boundary test",
        "Expected": "0: GREEN | 2: AMBER | 4: RED",
        "Actual": " | ".join(missed_details),
        "Result": "PASS" if missed_passed else "FAIL",
        "Triggered rules": "Missed-check-in thresholds",
    })

    return pd.DataFrame(results)


# ---------------- PAGE INTERFACE ----------------

st.title("VCU Validation & Synthetic Data")

st.write(
    "Generate fictional patient records and validate "
    "the VCU alert engine against predefined scenarios."
)

st.info(
    "Synthetic records are fictional and intended for demonstration "
    "and software testing only."
)

st.warning(
    "Passing software tests confirms expected rule behaviour only. "
    "It does not establish clinical validity or replace clinician review."
)


# ---------------- SYNTHETIC DATA GENERATOR ----------------

st.header("Synthetic patient data")

st.write(
    "Generate 30 fictional patients with simulated recovery "
    "patterns and check-in histories."
)

if st.button("Generate 30 synthetic patients", type="primary"):
    try:
        with st.spinner("Generating synthetic patient records..."):

            patients_df, checkins_df, consent_df = (
                generate_synthetic_data()
            )

            save_synthetic_data(
                patients_df,
                checkins_df,
                consent_df,
            )

            st.session_state["synthetic_summary"] = {
                "patients": len(patients_df),
                "checkins": len(checkins_df),
                "consent": len(consent_df),
            }

            st.session_state["synthetic_preview"] = patients_df

            st.session_state["synthetic_error"] = None

    except Exception as error:
        st.session_state["synthetic_error"] = str(error)


if st.session_state.get("synthetic_error"):
    st.error(
        "Synthetic data generation failed: "
        + st.session_state["synthetic_error"]
    )

summary = st.session_state.get("synthetic_summary")

if summary:
    st.success("Synthetic data generated and saved successfully!")

    col1, col2, col3 = st.columns(3)

    col1.metric("Synthetic patients", summary["patients"])
    col2.metric("Check-in records", summary["checkins"])
    col3.metric("Consent records", summary["consent"])

    st.caption(
        "Only records with synthetic IDs are replaced when "
        "the generator is run again. Existing non-synthetic "
        "records are preserved."
    )

    st.subheader("Synthetic patient preview")

    st.dataframe(
        st.session_state["synthetic_preview"],
        use_container_width=True,
        hide_index=True,
    )


st.divider()


# ---------------- GOLD TEST RUNNER ----------------

st.header("Gold test validation")

col1, col2 = st.columns(2)

with col1:
    st.metric("Gold scenarios", "12")

with col2:
    st.metric("Total test groups", "13")

if st.button("Run all gold test cases"):
    try:
        st.session_state["gold_results"] = run_validation()
        st.session_state["gold_run_error"] = None

    except Exception as error:
        st.session_state["gold_results"] = None
        st.session_state["gold_run_error"] = str(error)


if st.session_state.get("gold_run_error"):
    st.error(
        "The validation could not run: "
        + st.session_state["gold_run_error"]
    )


results = st.session_state.get("gold_results")

if results is not None:
    passed = int((results["Result"] == "PASS").sum())
    failed = len(results) - passed

    st.divider()
    st.subheader("Validation results")

    col1, col2, col3 = st.columns(3)

    col1.metric("Total", len(results))
    col2.metric("Passed", passed)
    col3.metric("Failed", failed)

    if failed == 0:
        st.success("All 13 test groups passed.")
    else:
        st.error(f"{failed} test group(s) failed.")

    st.dataframe(
        results,
        use_container_width=True,
        hide_index=True,
    )

    csv_data = results.to_csv(index=False).encode("utf-8")

    st.download_button(
        "Download validation report",
        data=csv_data,
        file_name="VCU_validation_report.csv",
        mime="text/csv",
    )
else:
    st.caption(
        "Click the button above to execute the validation suite."
    )
