# UC08 Readiness Checklist

See the [companion guide](UC08-companion-guide.md) for files and expected results. To test one interaction, complete "All participants" and that interaction. Interactions 1 and 7 are not built.

---

## All participants

- [ ] FHIR server is empty, or UC08 has its own partition
- [ ] Starting bundle loads without errors
- [ ] Referral is matched on `REF-2027-008`
- [ ] One referral `Task` is updated through the workflow

---

## Interaction 2: Referral (2027-02-02)

### Path A — FHIR

**Nephrology practice / EHR**
- [ ] Sends the referral, `Task` and referenced resources together
- [ ] Displays the acceptance and owner

**Dental practice / PMS**
- [ ] Stores the referral, `Task` and clinical data
- [ ] Displays the diagnoses, medications, allergies and coverage
- [ ] Sets the `Task` to `accepted`, with an owner

### Path B — 360X

**Nephrology practice / EHR**
- [ ] Sends a referral package from the [360X folder](../360x/README.md)

**Bridge**
- [ ] Converts the package to the ODE referral and keeps the original note

---

## Interaction 3: Patient-Supplied Medications (2027-02-04)

**Patient app**
- [ ] Retrieves the medications from the nephrology EHR
- [ ] Sends the list with its source

**Dental practice / PMS**
- [ ] Displays eight medications, with Angela as the source

---

## Interaction 4: Provider Access (2027-02-04)

**Payer**
- [ ] Returns seven medications for Angela

**Dental practice / PMS**
- [ ] Displays Humana's history apart from Angela's list
- [ ] Shows that aspirin is not in Humana's history

---

## Interaction 5: Clinical Information Request (2027-02-04 to 02-05)

**Dental practice / PMS**
- [ ] Records the dental findings as text
- [ ] Sends the information request, linked to the referral `Task`
- [ ] Displays the labs and the medication guidance

**Nephrology practice / EHR**
- [ ] Displays the request
- [ ] Returns five labs with LOINC codes, and the guidance
- [ ] Sets the request to `completed`

---

## Interaction 6: Treatment and Report (2027-02-11 to 03-16)

**Dental practice / PMS**
- [ ] Sets the `Task` to `in-progress` at the first treatment visit
- [ ] Records each extraction by tooth and scaling and root planing by quadrant
- [ ] Sends [`diagnosticreport-oral-evaluation.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-06/diagnosticreport-oral-evaluation.json)
- [ ] Sets the `Task` to `completed`, with the report as output

**Nephrology practice / EHR**
- [ ] Displays the report and its outcome
- [ ] Sets the referral to `completed`

---

## Patient App

- [ ] Subscription is active before Interaction 2
- [ ] Displays two notifications: referral accepted, dental treatment complete
- [ ] Displays nothing for the information request

---

## Status

- Test data checked against this document.
- Not yet run between live systems.
- Clinical content needs clinician review.
