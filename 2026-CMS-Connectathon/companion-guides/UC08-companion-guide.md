# UC08 Companion Guide — Oral Evaluation Before Kidney Transplant

**Status:** UC08A interactions 2–6 built in FHIR R4. Interactions 1 and 7 are not built. UC08B has no files.

| Role | Organization |
|---|---|
| Patient | Angela Brooks, 58, Cincinnati, OH |
| Referring | Dr. Helen Voss, The Kidney and Hypertension Center |
| Receiving | Dr. Samuel Okafor, Northside Health Center |
| Payer | Humana Medicare Advantage (synthetic coverage rules and history) |

See also: use cases [UC08A](../use-cases/UC08-Kidney-dialysis-clearance/UC08A-Kidney-Transplant-Dental-Clearance.md) and [UC08B](../use-cases/UC08-Kidney-dialysis-clearance/UC08B-Kidney-Transplant-Dental-Clearance-original-medicare.md), [interactions](../use-cases/UC08-Kidney-dialysis-clearance/interactions/README.md), [readiness checklist](UC08-readiness-checklist.md), [stakeholder matrix](stakeholder-matrix.md).

---

## 0. Business Overview

- **I1:** Dr. Voss's office checks Humana's requirements for a kidney transplant. A dentist's report is needed.
- **I2:** Dr. Voss refers Angela for an oral evaluation. Northside accepts.
- **I3:** Angela shares her medication list from her app.
- **I4:** Northside retrieves her medication history from Humana.
- **I5:** Dr. Okafor examines Angela and asks Dr. Voss's office for labs and medication guidance.
- **I6:** Dr. Okafor treats the infection, re-evaluates, and sends the oral evaluation report. Dr. Voss's office closes the referral.
- **I7:** Dr. Voss's office submits the prior authorization with the report. Humana approves it.

---

## 1. Testing One Part

| To test | Go to | Load first |
|---|---|---|
| Medical-to-dental referral | [Interaction 2](#8-interaction-2-oral-evaluation-referral) | `durable/`, `base/` |
| Referral by 360X | [Interaction 2](#8-interaction-2-oral-evaluation-referral) | [360X messages](../360x/README.md) |
| Medications from a patient app | [Interaction 3](#9-interaction-3-patient-supplied-medications) | [`interaction-02-bundle.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-02/interaction-02-bundle.json) |
| Medication history from a payer | [Interaction 4](#10-interaction-4-provider-access) | [`interaction-03-bundle.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-03/interaction-03-bundle.json) |
| Asking another practice for records | [Interaction 5](#11-interaction-5-clinical-information-request) | [`interaction-04-bundle.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-04/interaction-04-bundle.json) |
| Oral evaluation report and closure | [Interaction 6](#12-interaction-6-oral-evaluation-report) | [`interaction-05-bundle.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-05/interaction-05-bundle.json) |
| Patient notifications | [Patient-facing app](#6-patient-facing-app) | [`interaction-02-bundle.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-02/interaction-02-bundle.json) |

Each bundle includes all earlier interactions. To test an interaction, load the bundle before it, create the new resources, and compare with the bundle for that interaction.

---

## 2. Implementation Guides by Interaction

| Interaction | Standards |
|---|---|
| **I1** | Da Vinci CRD, DTR; SMART App Launch |
| **I2** | ODE; HL7 Clinical Order Workflows (COW); US Core; Subscriptions Backport. Optional: IHE 360X |
| **I3** | SMART App Launch; US Core; ODE medication list |
| **I4** | Da Vinci PDex (Provider Access API); US Core |
| **I5** | Da Vinci CDex; US Core; ODE |
| **I6** | ODE; COW; US Core; Subscriptions Backport. Optional: IHE 360X |
| **I7** | Da Vinci PAS; CDex or ARex for the attachment (not decided) |

Out of scope: X12 270/271, 837D, 835; the transplant center referral; radiograph images.

---

## 3. Referral Workflow (COW)

The `ServiceRequest` is the referral and is updated only by the nephrology practice. The `Task` tracks the dental work and is updated by Northside.

| Date | `Task` | `ServiceRequest` | File |
|---|---|---|---|
| 02-02, 11:00 | `requested`, `referral-sent` | `active` | [`task-dental-clearance-referral.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-02/task-dental-clearance-referral.json) |
| 02-02, 11:30 | `accepted`, `scheduled`, owner Northside | `active` | [`task-dental-clearance-referral-accepted.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-02/task-dental-clearance-referral-accepted.json) |
| 02-11 | `in-progress` | `active` | [`task-dental-clearance-referral-in-progress.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-06/task-dental-clearance-referral-in-progress.json) |
| 03-16, 11:30 | `completed`, `outcome-final` | `active` | [`task-dental-clearance-referral-completed.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-06/task-dental-clearance-referral-completed.json) |
| 03-16, 11:35 | `completed` | `completed` | [`servicerequest-dental-clearance-referral-completed.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-06/servicerequest-dental-clearance-referral-completed.json) |

- The four `Task` files are versions of one resource, `Task/task-dental-clearance-referral`. Load in order with `PUT`.
- The information request in I5 is a separate `Task`, `Task/task-clinical-information-request`. `partOf` points to the referral `Task`.
- The I2 bundle has the `requested` version. The I3 to I5 bundles have `accepted`. The I6 bundle has `completed`. The `in-progress` version and the completed `ServiceRequest` are in no bundle; load them separately.
- COW version: 1.0.0-ballot.

---

## 4. Setup by Role

### 4a. Nephrology practice / EHR (I2, I5, I6)

1. Load [`patient-angela-brooks.json`](../fhir-resources/purpose-built/uc08-kidney/base/patients/patient-angela-brooks.json), both coverages and the five conditions.
2. **I2:** Send [`servicerequest-dental-clearance-referral.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-02/servicerequest-dental-clearance-referral.json) and [`task-dental-clearance-referral.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-02/task-dental-clearance-referral.json) with the referenced resources. A practice without FHIR sends the [360X messages](../360x/README.md).
3. **I3:** Serve Angela's records to her app (§170.315(g)(10)).
4. **I5:** Receive the information request. Return the labs and guidance. Set the request to `completed`.
5. **I6:** Receive the oral evaluation report. Set the referral to `completed`.

### 4b. Dental practice / PMS (I2–I6)

1. **I2:** Receive the referral. Store the referral identifier, `REF-2027-008`. Set the `Task` to `accepted` with an owner.
2. **I3, I4:** Store Angela's list and Humana's history separately, each with its source.
3. **I5:** Record the findings. Send the information request.
4. **I6:** Record the treatment. Send the report. Set the `Task` to `completed`.

Dental findings are text. They carry no diagnosis code.

### 4c. Payer (I4)

Return the seven `MedicationDispense` resources in [interaction 4](#10-interaction-4-provider-access) to Northside. Do not return aspirin, heparin or epoetin alfa.

### 4d. Patient app

See [section 6](#6-patient-facing-app).

---

## 5. Stubs

| Missing partner | Minimum |
|---|---|
| Nephrology practice | Sends the I2 referral and `Task`; answers the I5 request; receives the I6 report |
| Dental practice | Updates the `Task` through its four versions; sends the I5 request; returns the report |
| Payer | Returns the seven medication records |
| Patient app | Posts the I3 list; displays the notifications |

---

## 6. Patient-Facing App

1. Create [`subscription-angela-referral-status-app.json`](../fhir-resources/purpose-built/uc08-kidney/base/subscriptions/subscription-angela-referral-status-app.json).
2. Display a notification at each status below.
3. Retrieve and share the medication list through SMART App Launch (I3).

| Date | Notification | Trigger |
|---|---|---|
| 02-02 | "Northside Health Center accepted your dental referral. Your visit is February 4 at 10:00." | `Task` `accepted` |
| 03-16 | "Your dental treatment is complete. Northside sent the report to Dr. Voss." | `Task` `completed`, `outcome-final` |

- The wording is a suggestion. No file contains it.
- The subscription matches every `Task` for Angela, including the I5 information request. Display a notification only for `REF-2027-008`.
- No notification for `in-progress` or the information request.

---

## 7. Interaction 1: Coverage Requirements

[Interaction summary](../use-cases/UC08-Kidney-dialysis-clearance/interactions/uc08-i1-coverage-requirements.md) · 2027-02-02

Not built. Humana's requirement is not confirmed. To test the dental work, start at Interaction 2.

---

## 8. Interaction 2: Oral Evaluation Referral

[Interaction summary](../use-cases/UC08-Kidney-dialysis-clearance/interactions/uc08-i2-oral-evaluation-referral.md) · 2027-02-02

### Part A — Full sequence

1. Load durable and base files ([section 14](#14-resource-index)).
2. Send the referral, `Task`, referral note and `Provenance`.
3. Northside sets the `Task` to `accepted`.

### Part B — Starting here

Receiving system only: load [`interaction-02-bundle.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-02/interaction-02-bundle.json). To receive 360X, use `01-request-coded` or `02-request-semi-structured` in the [360X folder](../360x/README.md).

### Expected results

- [ ] Northside matches the referral to Angela and displays her diagnoses, medications and allergies.
- [ ] The requested service is displayed from text.
- [ ] Dr. Voss's office sees the acceptance and the owner.

### Resource Index — [`interaction-02/`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-02/)

| File | Type | Purpose |
|---|---|---|
| [`encounter-nephrology-visit.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-02/encounter-nephrology-visit.json) | Encounter | Nephrology visit |
| [`documentreference-referral-note.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-02/documentreference-referral-note.json) | DocumentReference | Referral note, with medications as text |
| [`servicerequest-dental-clearance-referral.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-02/servicerequest-dental-clearance-referral.json) | ServiceRequest | Referral, `active` |
| [`task-dental-clearance-referral.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-02/task-dental-clearance-referral.json) | Task | Referral `Task`, `requested` |
| [`task-dental-clearance-referral-accepted.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-02/task-dental-clearance-referral-accepted.json) | Task | Referral `Task`, `accepted`, owner Northside |
| [`provenance-dental-clearance-referral.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-02/provenance-dental-clearance-referral.json) | Provenance | Referral author and sender |

---

## 9. Interaction 3: Patient-Supplied Medications

[Interaction summary](../use-cases/UC08-Kidney-dialysis-clearance/interactions/uc08-i3-patient-supplied-medications.md) · 2027-02-04

### Part A — Continuing from Interaction 2

1. Angela's app retrieves her medications from the nephrology EHR.
2. The app sends the list to Northside.

### Part B — Starting here

Load [`interaction-02-bundle.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-02/interaction-02-bundle.json). Then create [`list-app-medications.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-03/list-app-medications.json) and its eight medications.

### Expected results

- [ ] Northside displays eight medications, with Angela as the source.
- [ ] The list includes aspirin. It does not include heparin or epoetin alfa.

### Resource Index — [`interaction-03/`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-03/)

| File | Type | Purpose |
|---|---|---|
| [`list-app-medications.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-03/list-app-medications.json) | List | Medication list from Angela's app |
| [`medicationrequest-app-insulin-glargine.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-03/medicationrequest-app-insulin-glargine.json) | MedicationRequest | Insulin glargine |
| [`medicationrequest-app-amlodipine.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-03/medicationrequest-app-amlodipine.json) | MedicationRequest | Amlodipine |
| [`medicationrequest-app-carvedilol.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-03/medicationrequest-app-carvedilol.json) | MedicationRequest | Carvedilol |
| [`medicationrequest-app-aspirin.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-03/medicationrequest-app-aspirin.json) | MedicationRequest | Aspirin, over the counter |
| [`medicationrequest-app-clopidogrel.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-03/medicationrequest-app-clopidogrel.json) | MedicationRequest | Clopidogrel |
| [`medicationrequest-app-atorvastatin.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-03/medicationrequest-app-atorvastatin.json) | MedicationRequest | Atorvastatin |
| [`medicationrequest-app-sevelamer.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-03/medicationrequest-app-sevelamer.json) | MedicationRequest | Sevelamer carbonate |
| [`medicationrequest-app-cinacalcet.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-03/medicationrequest-app-cinacalcet.json) | MedicationRequest | Cinacalcet |
| [`provenance-app-medications.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-03/provenance-app-medications.json) | Provenance | Source of the list |

---

## 10. Interaction 4: Provider Access

[Interaction summary](../use-cases/UC08-Kidney-dialysis-clearance/interactions/uc08-i4-provider-access.md) · 2027-02-04

### Part A — Continuing from Interaction 3

1. Northside requests Angela's medication history from Humana.
2. Humana returns seven medications.

### Part B — Starting here

Load [`interaction-03-bundle.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-03/interaction-03-bundle.json).

### Expected results

- [ ] Humana's history is displayed apart from Angela's list.
- [ ] Clopidogrel is in the referral, Angela's list and Humana's history.
- [ ] Aspirin is in the referral and Angela's list only.

### Resource Index — [`interaction-04/`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-04/)

| File | Type | Purpose |
|---|---|---|
| [`medicationdispense-humana-insulin-glargine.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-04/medicationdispense-humana-insulin-glargine.json) | MedicationDispense | Insulin glargine |
| [`medicationdispense-humana-amlodipine.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-04/medicationdispense-humana-amlodipine.json) | MedicationDispense | Amlodipine |
| [`medicationdispense-humana-carvedilol.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-04/medicationdispense-humana-carvedilol.json) | MedicationDispense | Carvedilol |
| [`medicationdispense-humana-clopidogrel.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-04/medicationdispense-humana-clopidogrel.json) | MedicationDispense | Clopidogrel |
| [`medicationdispense-humana-atorvastatin.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-04/medicationdispense-humana-atorvastatin.json) | MedicationDispense | Atorvastatin |
| [`medicationdispense-humana-sevelamer.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-04/medicationdispense-humana-sevelamer.json) | MedicationDispense | Sevelamer carbonate |
| [`medicationdispense-humana-cinacalcet.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-04/medicationdispense-humana-cinacalcet.json) | MedicationDispense | Cinacalcet |
| [`provenance-humana-medication-history.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-04/provenance-humana-medication-history.json) | Provenance | Source of the history |

---

## 11. Interaction 5: Clinical Information Request

[Interaction summary](../use-cases/UC08-Kidney-dialysis-clearance/interactions/uc08-i5-clinical-information-request.md) · 2027-02-04 to 02-05

### Part A — Continuing from Interaction 4

1. Record the evaluation, findings and radiographs.
2. Send the information request.
3. The nephrology practice returns the labs and guidance.

### Part B — Starting here

Load [`interaction-04-bundle.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-04/interaction-04-bundle.json). Nephrology practice only: also load [`task-clinical-information-request.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-05/task-clinical-information-request.json) and return the answer.

### Expected results

- [ ] The request is linked to the referral `Task`.
- [ ] Northside displays five labs with units and collection dates.
- [ ] Dr. Okafor can see the clopidogrel guidance.

### Resource Index — [`interaction-05/`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-05/)

| File | Type | Purpose |
|---|---|---|
| [`encounter-dental-evaluation.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-05/encounter-dental-evaluation.json) | Encounter | Dental evaluation |
| [`procedure-comprehensive-evaluation.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-05/procedure-comprehensive-evaluation.json) | Procedure | Oral evaluation, `D0150` |
| [`procedure-full-mouth-radiographs.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-05/procedure-full-mouth-radiographs.json) | Procedure | Full-mouth series, text only |
| [`procedure-panoramic-radiograph.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-05/procedure-panoramic-radiograph.json) | Procedure | Panoramic radiograph, `D0330` |
| [`condition-periodontitis.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-05/condition-periodontitis.json) | Condition | Generalized periodontitis, stage II, grade B |
| [`condition-tooth19-abscess.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-05/condition-tooth19-abscess.json) | Condition | Periapical abscess, tooth #19 |
| [`condition-tooth3-retained-roots.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-05/condition-tooth3-retained-roots.json) | Condition | Retained roots, tooth #3 |
| [`observation-periodontal-findings.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-05/observation-periodontal-findings.json) | Observation | Probing depths, bleeding, bone loss |
| [`observation-dentition.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-05/observation-dentition.json) | Observation | Teeth present |
| [`task-clinical-information-request.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-05/task-clinical-information-request.json) | Task | Information request, `requested` |
| [`task-clinical-information-request-completed.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-05/task-clinical-information-request-completed.json) | Task | Information request, `completed`, with the answer |
| [`documentreference-nephrology-guidance.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-05/documentreference-nephrology-guidance.json) | DocumentReference | Dialysis schedule and medication guidance |
| [`observation-lab-hemoglobin.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-05/observation-lab-hemoglobin.json) | Observation | Hemoglobin 10.8 g/dL |
| [`observation-lab-platelets.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-05/observation-lab-platelets.json) | Observation | Platelets 182 ×10³/µL |
| [`observation-lab-inr.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-05/observation-lab-inr.json) | Observation | INR 1.0 |
| [`observation-lab-potassium.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-05/observation-lab-potassium.json) | Observation | Potassium 4.9 mmol/L |
| [`observation-lab-hba1c.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-05/observation-lab-hba1c.json) | Observation | Hemoglobin A1c 7.4% |
| [`provenance-nephrology-response.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-05/provenance-nephrology-response.json) | Provenance | Author and sender of the answer |

---

## 12. Interaction 6: Oral Evaluation Report

[Interaction summary](../use-cases/UC08-Kidney-dialysis-clearance/interactions/uc08-i6-oral-evaluation-report.md) · 2027-02-11 to 03-16

### Part A — Continuing from Interaction 5

1. Set the `Task` to `in-progress` at the first treatment visit.
2. Record the extractions and scaling and root planing.
3. Record the re-evaluation.
4. Send the report and complete the `Task`.
5. The nephrology practice completes the referral.

### Part B — Starting here

Load [`interaction-05-bundle.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-05/interaction-05-bundle.json). Report only: compare with [`diagnosticreport-oral-evaluation.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-06/diagnosticreport-oral-evaluation.json).

### Expected results

- [ ] Dr. Voss's office receives the report on `REF-2027-008`, with the outcome "Findings, treatment complete".
- [ ] The report opens as text for a system that does not read the coded outcome.
- [ ] Scaling and root planing is recorded once for each quadrant.
- [ ] The `Task` is `completed` before the referral is.

### Resource Index — [`interaction-06/`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-06/)

| File | Type | Purpose |
|---|---|---|
| [`task-dental-clearance-referral-in-progress.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-06/task-dental-clearance-referral-in-progress.json) | Task | Referral `Task`, `in-progress` |
| [`encounter-extractions.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-06/encounter-extractions.json) | Encounter | Extraction visit |
| [`procedure-extraction-tooth19.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-06/procedure-extraction-tooth19.json) | Procedure | Extraction, tooth #19, text only |
| [`procedure-root-removal-tooth3.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-06/procedure-root-removal-tooth3.json) | Procedure | Retained roots, tooth #3, text only |
| [`encounter-srp-right.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-06/encounter-srp-right.json) | Encounter | Scaling and root planing visit, right side |
| [`procedure-srp-upper-right.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-06/procedure-srp-upper-right.json) | Procedure | Upper right quadrant, `D4341` |
| [`procedure-srp-lower-right.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-06/procedure-srp-lower-right.json) | Procedure | Lower right quadrant, `D4341` |
| [`encounter-srp-left.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-06/encounter-srp-left.json) | Encounter | Scaling and root planing visit, left side |
| [`procedure-srp-upper-left.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-06/procedure-srp-upper-left.json) | Procedure | Upper left quadrant, `D4341` |
| [`procedure-srp-lower-left.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-06/procedure-srp-lower-left.json) | Procedure | Lower left quadrant, `D4341` |
| [`encounter-re-evaluation.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-06/encounter-re-evaluation.json) | Encounter | Re-evaluation visit |
| [`procedure-re-evaluation.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-06/procedure-re-evaluation.json) | Procedure | Re-evaluation, text only |
| [`observation-active-oral-infection.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-06/observation-active-oral-infection.json) | Observation | Active oral infection: `false` |
| [`observation-extraction-sites.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-06/observation-extraction-sites.json) | Observation | Extraction sites healed |
| [`diagnosticreport-oral-evaluation.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-06/diagnosticreport-oral-evaluation.json) | DiagnosticReport | Oral evaluation report |
| [`provenance-oral-evaluation-report.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-06/provenance-oral-evaluation-report.json) | Provenance | Report author and sender |
| [`task-dental-clearance-referral-completed.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-06/task-dental-clearance-referral-completed.json) | Task | Referral `Task`, `completed`, with the report |
| [`servicerequest-dental-clearance-referral-completed.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-06/servicerequest-dental-clearance-referral-completed.json) | ServiceRequest | Referral, `completed`, by Dr. Voss's office |

---

## 13. Interaction 7: Prior Authorization

[Interaction summary](../use-cases/UC08-Kidney-dialysis-clearance/interactions/uc08-i7-prior-authorization.md) · 2027-03-17 to 03-19

Not built. The attachment is [`diagnosticreport-oral-evaluation.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-06/diagnosticreport-oral-evaluation.json).

---

## 14. Resource Index

Load order: durable, base, then interactions in sequence. Or load one bundle, which includes everything up to that interaction.

| Bundle | Resources | New |
|---|---:|---:|
| [`interaction-02-bundle.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-02/interaction-02-bundle.json) | 30 | — |
| [`interaction-03-bundle.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-03/interaction-03-bundle.json) | 40 | 10 |
| [`interaction-04-bundle.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-04/interaction-04-bundle.json) | 48 | 8 |
| [`interaction-05-bundle.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-05/interaction-05-bundle.json) | 65 | 17 |
| [`interaction-06-bundle.json`](../fhir-resources/purpose-built/uc08-kidney/interactions/interaction-06/interaction-06-bundle.json) | 80 | 15 |

All entries use `PUT`. Load one use case per server or partition; some use cases share resource ids.

### Durable — [`../fhir-resources/durable/`](../fhir-resources/durable/)

| File | Type | Purpose |
|---|---|---|
| [`org-kidney-hypertension-center.json`](../fhir-resources/durable/organizations/org-kidney-hypertension-center.json) | Organization | Nephrology practice |
| [`org-northside-health-center.json`](../fhir-resources/durable/organizations/org-northside-health-center.json) | Organization | Dental practice |
| [`org-humana.json`](../fhir-resources/durable/organizations/org-humana.json) | Organization | Medical plan |
| [`org-humana-dental.json`](../fhir-resources/durable/organizations/org-humana-dental.json) | Organization | Dental plan |
| [`org-uc-health.json`](../fhir-resources/durable/organizations/org-uc-health.json) | Organization | Transplant center. Not used by interactions 2 to 6 |
| [`pract-helen-voss.json`](../fhir-resources/durable/practitioners/pract-helen-voss.json) | Practitioner | Nephrologist |
| [`pract-samuel-okafor.json`](../fhir-resources/durable/practitioners/pract-samuel-okafor.json) | Practitioner | General dentist |
| [`loc-kidney-hypertension-center.json`](../fhir-resources/durable/locations/loc-kidney-hypertension-center.json) | Location | Nephrology practice address |
| [`loc-northside-health-center.json`](../fhir-resources/durable/locations/loc-northside-health-center.json) | Location | Dental practice address |
| [`endpoint-kidney-hypertension-center.json`](../fhir-resources/durable/endpoints/endpoint-kidney-hypertension-center.json) | Endpoint | Nephrology practice endpoint (example address) |
| [`endpoint-northside-health-center.json`](../fhir-resources/durable/endpoints/endpoint-northside-health-center.json) | Endpoint | Dental practice endpoint (example address) |
| [`endpoint-humana.json`](../fhir-resources/durable/endpoints/endpoint-humana.json) | Endpoint | Humana endpoint (example address) |
| [`insplan-humana-medicare-advantage-2027.json`](../fhir-resources/durable/insurance-plans/insplan-humana-medicare-advantage-2027.json) | InsurancePlan | Medicare Advantage plan |

### Base — [`../fhir-resources/purpose-built/uc08-kidney/base/`](../fhir-resources/purpose-built/uc08-kidney/base/)

| File | Type | Purpose |
|---|---|---|
| [`allergyintolerance-angela-nka.json`](../fhir-resources/purpose-built/uc08-kidney/base/allergies/allergyintolerance-angela-nka.json) | AllergyIntolerance | No known drug allergies |
| [`condition-angela-dialysis-dependence.json`](../fhir-resources/purpose-built/uc08-kidney/base/conditions/condition-angela-dialysis-dependence.json) | Condition | Dialysis dependence, `Z99.2` |
| [`condition-angela-esrd.json`](../fhir-resources/purpose-built/uc08-kidney/base/conditions/condition-angela-esrd.json) | Condition | ESRD, `N18.6` |
| [`condition-angela-hypertensive-ckd.json`](../fhir-resources/purpose-built/uc08-kidney/base/conditions/condition-angela-hypertensive-ckd.json) | Condition | Hypertensive CKD, `I12.0` |
| [`condition-angela-insulin-use.json`](../fhir-resources/purpose-built/uc08-kidney/base/conditions/condition-angela-insulin-use.json) | Condition | Long-term insulin use, `Z79.4` |
| [`condition-angela-t2dm-ckd.json`](../fhir-resources/purpose-built/uc08-kidney/base/conditions/condition-angela-t2dm-ckd.json) | Condition | Type 2 diabetes with diabetic CKD, `E11.22` |
| [`coverage-angela-brooks-humana-dental.json`](../fhir-resources/purpose-built/uc08-kidney/base/coverage/coverage-angela-brooks-humana-dental.json) | Coverage | Supplemental dental coverage |
| [`coverage-angela-brooks-humana-ma.json`](../fhir-resources/purpose-built/uc08-kidney/base/coverage/coverage-angela-brooks-humana-ma.json) | Coverage | Medical coverage |
| [`patient-angela-brooks.json`](../fhir-resources/purpose-built/uc08-kidney/base/patients/patient-angela-brooks.json) | Patient | Patient |
| [`role-helen-voss-nephrology.json`](../fhir-resources/purpose-built/uc08-kidney/base/practitioner-roles/role-helen-voss-nephrology.json) | PractitionerRole | Dr. Voss at the nephrology practice |
| [`role-samuel-okafor-dental.json`](../fhir-resources/purpose-built/uc08-kidney/base/practitioner-roles/role-samuel-okafor-dental.json) | PractitionerRole | Dr. Okafor at Northside |
| [`subscription-angela-referral-status-app.json`](../fhir-resources/purpose-built/uc08-kidney/base/subscriptions/subscription-angela-referral-status-app.json) | Subscription | Status notifications to Angela's app |
| [`subscription-angela-referral-status-khc.json`](../fhir-resources/purpose-built/uc08-kidney/base/subscriptions/subscription-angela-referral-status-khc.json) | Subscription | Status notifications to Dr. Voss's office |

---

## 15. UC08B: Original Medicare and Ohio Medicaid

No FHIR files. The clinical story and dates are the same.

| | UC08A | UC08B |
|---|---|---|
| Medical coverage | Humana Medicare Advantage | Original Medicare |
| Dental coverage | Humana supplemental dental | Ohio Medicaid, CareSource |
| I1 and I7 | Humana prior authorization | Do not apply |
| I4 | Humana Provider Access API | Medicare provider data API, not confirmed |

To test UC08B with the UC08A files, replace the two `Coverage` resources and the payer, and skip I4.

---

## 16. Tooling

- **FHIR R4 server.** Load files with `PUT [base]/{type}/{id}` and bundles with `POST [base]`.
- **Validation.** HL7 FHIR Validator, using each file's `meta.profile`. Allow example web addresses (`-allow-example-urls true`). No errors.
- **SMART registration.** Register with each server before the event. Do not commit client secrets.

---

## 17. Known Limitations

| Item | Detail |
|---|---|
| I1 and I7 | Not built. Humana's requirement and the requester are not confirmed |
| Full-mouth series, extractions, re-evaluation | Text only. `D0210`, `D7140` and `D0170` are in the use case and not in the FHIR files |
| Quadrants | Text only. Code system not verified |
| Humana fill dates | One assumed date, 2027-01-12 |
| Medication doses | None given |
| Antibiotic prophylaxis | Not in the guidance; needs the nephrologist |
| Radiographs | Recorded as procedures. No images |
| Referral is `active` in the I6 bundle | Load the completed referral separately |
| Resource ids | Older ids contain "clearance". Kept, because other systems use them |

Report anything else as an issue in this repository.
