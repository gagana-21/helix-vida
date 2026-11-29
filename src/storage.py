"""CSV storage locally; isolated temporary session storage in public demo mode."""

import os
from datetime import datetime

import pandas as pd
import streamlit as st

PATIENTS_FILE = "patients.csv"
CHECKINS_FILE = "checkins.csv"
CONSENT_FILE = "consent.csv"
CONTACTS_FILE = "contacts.csv"

PATIENT_COLUMNS = [
    "Patient ID", "Patient Name", "Age", "Diabetes Type",
    "Discharge Date", "Hospital", "Recovery notes",
]
CHECKIN_COLUMNS = [
    "Patient ID", "Date", "Glucose", "Took medicines",
    "Symptoms", "Status", "Reasons",
]
CONSENT_COLUMNS = ["Patient ID", "Consent"]
CONTACT_COLUMNS = ["Patient ID", "Called at", "Navigator", "Status at call", "Note"]


def is_public_demo():
    """Enable temporary per-Streamlit-session storage only when explicitly configured."""
    if os.getenv("VCU_PUBLIC_DEMO", "").strip().lower() == "true":
        return True
    try:
        return str(st.secrets.get("VCU_PUBLIC_DEMO", "false")).strip().lower() == "true"
    except Exception:
        return False


def _load_table(session_key, filename, columns):
    if is_public_demo():
        if session_key not in st.session_state:
            st.session_state[session_key] = pd.DataFrame(columns=columns)
        return st.session_state[session_key].copy()

    if os.path.exists(filename):
        return pd.read_csv(filename, dtype=str).fillna("")
    return pd.DataFrame(columns=columns)


def _save_table(session_key, filename, dataframe):
    if is_public_demo():
        st.session_state[session_key] = dataframe.copy()
    else:
        dataframe.to_csv(filename, index=False)


def load_patients():
    return _load_table("_vcu_demo_patients", PATIENTS_FILE, PATIENT_COLUMNS)


def add_patient(patient_data: dict) -> bool:
    """Add a patient; return False when the patient ID already exists."""
    patients = load_patients()
    patient_id = str(patient_data.get("Patient ID", "")).strip()
    if not patient_id:
        return False
    if not patients.empty and patient_id in patients["Patient ID"].astype(str).values:
        return False

    new_patient = pd.DataFrame([patient_data])
    updated = pd.concat([patients, new_patient], ignore_index=True)
    _save_table("_vcu_demo_patients", PATIENTS_FILE, updated)
    return True


def load_checkins():
    return _load_table("_vcu_demo_checkins", CHECKINS_FILE, CHECKIN_COLUMNS)


def save_checkin(row: dict):
    checkins = load_checkins()
    updated = pd.concat([checkins, pd.DataFrame([row])], ignore_index=True)
    _save_table("_vcu_demo_checkins", CHECKINS_FILE, updated)


def get_consent(patient_id: str) -> bool:
    consent = _load_table("_vcu_demo_consent", CONSENT_FILE, CONSENT_COLUMNS)
    if consent.empty or "Patient ID" not in consent.columns:
        return False
    rows = consent[consent["Patient ID"].astype(str) == str(patient_id)]
    return (not rows.empty) and str(rows.iloc[-1]["Consent"]).lower() == "yes"


def set_consent(patient_id: str, value: bool):
    consent = _load_table("_vcu_demo_consent", CONSENT_FILE, CONSENT_COLUMNS)
    consent = consent[consent["Patient ID"].astype(str) != str(patient_id)]
    new_row = pd.DataFrame([{
        "Patient ID": str(patient_id),
        "Consent": "yes" if value else "no",
    }])
    updated = pd.concat([consent, new_row], ignore_index=True)
    _save_table("_vcu_demo_consent", CONSENT_FILE, updated)


def load_contacts():
    return _load_table("_vcu_demo_contacts", CONTACTS_FILE, CONTACT_COLUMNS)


def save_contact(patient_id: str, navigator: str, note: str, status: str):
    row = {
        "Patient ID": str(patient_id),
        "Called at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "Navigator": navigator,
        "Status at call": status,
        "Note": note,
    }
    contacts = load_contacts()
    updated = pd.concat([contacts, pd.DataFrame([row])], ignore_index=True)
    _save_table("_vcu_demo_contacts", CONTACTS_FILE, updated)


def save_synthetic_data(patients_df, checkins_df, consent_df):
    """Replace only SYN-prefixed records, preserving all non-synthetic records."""
    def remove_synthetic(df):
        if df.empty or "Patient ID" not in df.columns:
            return df.copy()
        ids = df["Patient ID"].astype(str)
        return df.loc[~ids.str.startswith("SYN")].copy()

    patients = pd.concat(
        [remove_synthetic(load_patients()), patients_df], ignore_index=True
    )
    checkins = pd.concat(
        [remove_synthetic(load_checkins()), checkins_df], ignore_index=True
    )
    consent = _load_table("_vcu_demo_consent", CONSENT_FILE, CONSENT_COLUMNS)
    consent = pd.concat([remove_synthetic(consent), consent_df], ignore_index=True)
    contacts = remove_synthetic(load_contacts())

    _save_table("_vcu_demo_patients", PATIENTS_FILE, patients)
    _save_table("_vcu_demo_checkins", CHECKINS_FILE, checkins)
    _save_table("_vcu_demo_consent", CONSENT_FILE, consent)
    _save_table("_vcu_demo_contacts", CONTACTS_FILE, contacts)

    return {
        "patients": len(patients_df),
        "checkins": len(checkins_df),
        "consents": len(consent_df),
    }


def delete_patient(patient_id: str) -> bool:
    """Delete a patient and all associated check-in, consent, and call-log records."""
    patients = load_patients()
    if patients.empty or "Patient ID" not in patients.columns:
        return False

    updated_patients = patients[patients["Patient ID"].astype(str) != str(patient_id)]
    if len(updated_patients) == len(patients):
        return False

    _save_table("_vcu_demo_patients", PATIENTS_FILE, updated_patients)

    for key, filename, columns, loader in [
        ("_vcu_demo_checkins", CHECKINS_FILE, CHECKIN_COLUMNS, load_checkins),
        ("_vcu_demo_consent", CONSENT_FILE, CONSENT_COLUMNS,
         lambda: _load_table("_vcu_demo_consent", CONSENT_FILE, CONSENT_COLUMNS)),
        ("_vcu_demo_contacts", CONTACTS_FILE, CONTACT_COLUMNS, load_contacts),
    ]:
        table = loader()
        if "Patient ID" in table.columns:
            table = table[table["Patient ID"].astype(str) != str(patient_id)]
            _save_table(key, filename, table)

    return True
