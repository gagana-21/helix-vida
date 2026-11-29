# AI usage log

| Date | Tool | What we asked for | What we changed or rejected |
|------|------|-------------------|-----------------------------|
| 2026-11-29 | Fix the Streamlit app | Fixed a CSV file-name mismatch, inconsistent column names, broken else-blocks, ID handling, and typos in `app.py` | Compiled; logic traced | team ran the app end to end |
| 2026-11-29 | Read the project playbook | Summary and a step order for the remaining build | n/a | team reviewed the overview |
| 2026-11-29 | Alert engine, check-in page, dashboard, caregiver view | `src/alerts.py`, `src/storage.py`, three pages, JSON rules file | Compiled; engine run against sample cases | team tested pages in the browser |
| 2026-11-29 | Clinical rules (`rules/conditions.json`) | Draft glucose thresholds, symptom list and missed-check-in days | None. Not clinical knowledge we can vouch for | **Not verified.** Every rule is marked `verified: false`. Needs clinician review and real sources before use |
| 2026-11-29 | Gold test cases | 12 sample scenarios and a pytest runner | 12 of 12 passed against the draft rules | Pending: clinician to rewrite and extend, since the expected results depend on the rules |
| 2026-11-29 | Synthetic data | `make_synthetic.py` (30 fictional patients, seed 42) | Ran successfully | tested in the browser |
| 2026-11-29 | One-tap check-in and caregiver digest | New button and `daily_digest()` | Compiled; digest output inspected | reviewed by the team |
| 2026-11-29 | "Mark as called" feature | Call log in `src/storage.py` and the dashboard | Compiled; storage functions tested | tested in the browser|
| 2026-11-29 | Presentation | 11 slides built on the BioForge template with speaker notes | Rendered and checked for layout problems | team read every slide for accuracy |
## Things AI did not do

- It did not provide verified clinical thresholds or guideline citations. A web search for AssistHealth's services found no usable product information, so nothing in the project makes claims about their product.
- It did not use or generate any real patient data.
- It did not write the delete-patient-record feature (added by the team).
- It did not write the streamlit app primary interface (written by the team)

## Known limits of the AI-generated work

- Statistics on slides (4 red, 12 amber, 14 green) come from our own seeded synthetic data, not from a pilot.
- The illustrative timeline on the impact slide is a hypothetical scenario.
- AI-generated code may contain bugs we have not found. Please report any you see.
