import pandas as pd
import streamlit as st

from src.alerts import LEVEL_ORDER, load_rules, patient_status
from src.storage import (
    delete_patient,
    load_checkins,
    load_contacts,
    load_patients,
    save_contact,
)

st.set_page_config(page_title="Navigator Dashboard | VCU", page_icon="🧭", layout="wide")
st.title("🧭 Navigator Dashboard")

flash = st.session_state.pop("flash", None)
if flash:
    st.success(flash)

st.warning("Prototype with synthetic data only. Not clinically validated, not medical advice.")

rules = load_rules()
if not rules.get("reviewed_by_clinician", False):
    st.caption("⚠️ Alert rules have not been clinically reviewed yet.")

patients = load_patients()
checkins = load_checkins()
contacts = load_contacts()
if patients.empty:
    st.info("No patients yet. Register one on the main page or run make_synthetic.py.")
    st.stop()

# Most recent logged call per patient.
last_called = {}
if not contacts.empty:
    for pid, group in contacts.groupby("Patient ID"):
        last_called[str(pid)] = group["Called at"].max()

LABEL = {"green": "🟢 Green", "amber": "🟠 Amber", "red": "🔴 Red"}
rows = []
for _, patient in patients.iterrows():
    status_info = patient_status(patient, checkins, rules)
    patient_id = str(patient["Patient ID"])
    rows.append({
        "Patient ID": patient_id,
        "Name": patient["Patient Name"],
        "Status": LABEL[status_info["status"]],
        "Last check-in": status_info["last_checkin"],
        "Days since": status_info["days_since"],
        "Why flagged": "; ".join(status_info["reasons"]),
        "Last called": last_called.get(patient_id, "Not yet"),
        "_level": status_info["status"],
    })

df = pd.DataFrame(rows)
df["_order"] = df["_level"].map(LEVEL_ORDER)
df = df.sort_values(["_order", "Days since"], ascending=[False, False])

c1, c2, c3 = st.columns(3)
c1.metric("🔴 Red", int((df["_level"] == "red").sum()))
c2.metric("🟠 Amber", int((df["_level"] == "amber").sum()))
c3.metric("🟢 Green", int((df["_level"] == "green").sum()))

show = ["Patient ID", "Name", "Status", "Last check-in", "Days since", "Why flagged", "Last called"]

st.subheader("Needs review")
queue = df[df["_level"] != "green"]
if queue.empty:
    st.success("Nobody needs review right now.")
else:
    st.dataframe(queue[show], hide_index=True)

    st.subheader("Log a follow-up call")
    names = dict(zip(df["Patient ID"], df["Name"]))
    levels = dict(zip(df["Patient ID"], df["_level"]))
    with st.form("log_call"):
        call_patient_id = st.selectbox(
            "Patient",
            queue["Patient ID"].tolist(),
            format_func=lambda pid: f"{pid} - {names[pid]}",
        )
        navigator = st.text_input("Navigator name")
        note = st.text_area(
            "Call note (optional)",
            placeholder="Synthetic data only: no real patient details",
        )
        logged = st.form_submit_button("Mark as called")

    if logged:
        if not navigator.strip():
            st.error("Please enter the navigator's name.")
        else:
            save_contact(call_patient_id, navigator.strip(), note.strip(), levels[call_patient_id])
            st.session_state["flash"] = f"Call logged for {call_patient_id}."
            st.rerun()

st.subheader("All patients")
choice = st.selectbox("Filter", ["All", "Red", "Amber", "Green"])
view = df if choice == "All" else df[df["_level"] == choice.lower()]
st.dataframe(view[show], hide_index=True)

if not contacts.empty:
    with st.expander("Call log"):
        st.dataframe(contacts.sort_values("Called at", ascending=False), hide_index=True)

# Existing patient deletion feature retained.
st.divider()
st.subheader("Patient Management")
st.warning(
    "Deleting a patient permanently removes their patient, check-in, "
    "consent, and follow-up call records."
)

patient_options = patients["Patient ID"].dropna().astype(str).unique().tolist()
if patient_options:
    selected_id = st.selectbox(
        "Select patient to delete",
        patient_options,
        format_func=lambda pid: (
            f"{pid} — "
            f"{patients.loc[patients['Patient ID'].astype(str) == pid, 'Patient Name'].iloc[0]}"
        ),
        key="delete_patient_select",
    )
    selected_patient = patients[patients["Patient ID"].astype(str) == selected_id].iloc[0]
    st.write("**Selected patient details**")
    st.write(f"Patient ID: {selected_id}")
    st.write(f"Patient Name: {selected_patient['Patient Name']}")

    confirm_delete = st.checkbox(
        "I understand that this action cannot be undone.",
        key="confirm_patient_deletion",
    )
    if st.button("Delete Patient", type="primary"):
        if confirm_delete:
            if delete_patient(selected_id):
                st.success(f"Patient {selected_id} was deleted.")
                st.rerun()
            else:
                st.error("Patient could not be found or deleted.")
        else:
            st.error("Please confirm deletion first.")
else:
    st.info("There are no patients available to delete.")
