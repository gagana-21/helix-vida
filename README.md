# helix-vida
this repo consists of project related to post discharge care of the patients
# VCU: Virtual Care Unit

**BioForge 2026, Round 1** | Dayananda Sagar College of Engineering, Department of Biotechnology, in collaboration with AssistHealth

> We See You: a copilot for care navigators that shows who to call first after a patient leaves hospital.

**Prototype with synthetic data only. Not clinically validated and not a substitute for medical advice.**

## Problem statement

Post-hospitalisation recovery and monitoring, focused on diabetes (Type 1, Type 2 and gestational). After discharge, patients follow a stack of instructions alone, care navigators have large caseloads and no clear signal about who needs attention first, and family caregivers cannot see how recovery is going.

## Our approach

VCU does not replace human care navigation. It extends it. A patient checks in daily, a transparent rules engine grades each check-in green, amber or red, and the navigator sees a prioritised queue with a reason for every flag. Two things we focus on:

- **Silence is a signal.** A patient who stops checking in is flagged, not only a patient who reports a bad reading.
- **Human in the loop.** VCU never diagnoses. Red alerts go to a navigator, and every follow-up call is logged.

## Features

**Patient side**
- Patient registration with validation (missing fields, future discharge dates, duplicate IDs)
- Recovery plan generator that structures discharge instructions into a downloadable plan; anything missing says "confirm with healthcare team"
- Daily check-in (glucose, medicines, symptoms) with a neutral, non-diagnostic response
- One-tap check-in: "I took my medicines and I feel fine"
- Consent toggle for caregiver sharing (off by default)

**Care team side**
- Navigator dashboard: red/amber/green counts, a "Needs review" queue sorted by severity, and a "Why flagged" reason per patient
- Missed check-in detection (currently 2 days = amber, 4 days = red; team choice, adjustable in `rules/conditions.json`)
- Mark as called: navigators log each follow-up call (who, when, note), shown as "Last called" on the dashboard
- Caregiver view with plain-language status and glucose trend, only for patients who opted in
- Daily digest: one copyable sentence for family

**Privacy and safety**
- Delete patient record: removes a patient's record when initiated
- Synthetic data only; "not medical advice" notices on every page
- Clinical rules live in a JSON file, each with a `source` and a `verified` flag

## How the alert engine works

`rules/conditions.json` holds every rule (threshold, choice or symptom) with a level, a plain-language message, a source and a verified flag. `src/alerts.py` contains no medical numbers: it evaluates a check-in against the rules and the **worst level wins**. A patient's overall status combines their latest check-in with how long they have been silent.

> **Important:** the thresholds in `rules/conditions.json` are placeholders. Every rule has `"verified": false` and the dashboard shows a warning until a clinician reviews the file and sets `reviewed_by_clinician` to `true`.

## Project structure

```
app.py                       Home page: registration, patient list, recovery plan
pages/
  1_Daily_Check-in.py        Full and one-tap check-in, caregiver consent
  2_Navigator_Dashboard.py   Priority queue, why flagged, mark as called
  3_Caregiver_View.py        Consent-gated summary and daily digest
src/
  alerts.py                  Rules engine, patient status, daily digest
  storage.py                 CSV reading/writing
rules/conditions.json        Clinical rules as data
make_synthetic.py            Creates 30 synthetic patients (seeded)
tests/                       Gold test cases and test runner
AI_USAGE_LOG.md              How AI was used in this project
```

## Setup and run

Requires Python 3.10+.

```bash
pip install -r requirements.txt
python make_synthetic.py      # optional: 30 synthetic patients and check-ins
streamlit run app.py
```

Run the command from inside the project folder. The app reads and writes `patients.csv`, `checkins.csv`, `consent.csv` and `contacts.csv` in that folder. To reset the demo, delete them and re-run `make_synthetic.py`.

**Demo path:** register a patient, generate a recovery plan, submit a check-in with a red symptom, open the Navigator Dashboard, mark the patient as called, then open the Caregiver View (after switching sharing on).

## Data

All data is synthetic. `make_synthetic.py` (seed 42) creates 30 fictional patients with five patterns: steady, stopped checking in, low glucose, skipped medicines and wound symptoms. No real patient information is used anywhere.

## Testing

```bash
python -m pytest -v
```

`tests/gold_cases.csv` holds scenarios with expected statuses; `tests/test_alerts.py` checks the engine against them, plus the missed-check-in thresholds. The expected results must come from clinically verified rules, so the gold cases should be reviewed by a clinician alongside the rules file.

## Limitations

- Rules are not clinically verified yet (see above).
- No login or encryption: the prototype stores plain CSV files. A real deployment needs secure authentication, encrypted storage and a lawful basis for processing health data.
- Caregiver digests are copied manually; nothing is sent by SMS or WhatsApp.
- Not validated with real patients or navigators.

## Roadmap

Clinician-verified rules, secure login, SMS and WhatsApp alerts, support for more conditions through new rule files, regional-language check-ins, and a pilot with care navigators.

## AI usage

AI assistance was used for code, structure and presentation drafting. See [AI_USAGE_LOG.md](AI_USAGE_LOG.md) for what was generated and how it was checked.

## Team

[HelixVida]:
[Gagana N - technical,Git coordination and research]
[Mohana Kumari N J - research]
[Jamkhandi Ashtangika - Data fecthing]
[Rajani P V - technical coordination]
