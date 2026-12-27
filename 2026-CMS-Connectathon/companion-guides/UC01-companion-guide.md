# UC01 Companion Guide — Oral Evaluation Before Radiation for Tongue Cancer

**Status:** Interactions 1–4 built in FHIR R4. One HL7 v2 message, the referral order. No complete 360X package.

| Role | Organization |
|---|---|
| Patient | John Smith, 63, Philadelphia, PA |
| Referring | Dr. Marcus Whitfield, Fox Chase Cancer Center |
| Receiving | Dr. Andrew Bellweather, Penn Dental Medicine |
| Payer | Independence Blue Cross (IBX), Medicare Advantage (synthetic coverage rules and decisions) |

See also: [use case](../use-cases/UC01-medical-to-dental-tongue-cancer/UC01-Medical-to-Dental-Tongue-Cancer.md), [interactions](../use-cases/UC01-medical-to-dental-tongue-cancer/interactions/README.md), [readiness checklist](UC01-readiness-checklist.md), [stakeholder matrix](stakeholder-matrix.md).

---

## 0. Business Overview

- **I1:** John has stage IVA cancer of the tongue and chooses radiation with chemotherapy. IBX requires prior authorization, with a dentist's consultation. His radiation oncologist refers him to a dentist.
- **I2:** The dentist finds three teeth of concern and asks for the expected radiation dose at one of them. The cancer center returns 52 Gy.
- **I3:** Two teeth are extracted and heal. The dentist sends the oral evaluation report. The radiation oncologist closes the referral.
- **I4:** The report completes IBX's questionnaire. IBX approves the radiation.

---

## 1. Testing One Part

| To test | Go to | Load first |
|---|---|---|
| CRD at order signing | [Interaction 1](#7-interaction-1-radiation-order-coverage-requirements-and-dental-referral) | `durable/`, `base/` |
| DTR with an item left open | [Interaction 1](#7-interaction-1-radiation-order-coverage-requirements-and-dental-referral) | `durable/`, `base/` |
| Medical-to-dental referral | [Interaction 1](#7-interaction-1-radiation-order-coverage-requirements-and-dental-referral) | `durable/`, `base/` |
| Referral as HL7 v2 | [HL7 v2](#7a-hl7-v2-referral-order) | nothing |
| Radiation dose request | [Interaction 2](#8-interaction-2-oral-evaluation-and-radiation-dose) | [`interaction-01-bundle.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/interactions/interaction-01/interaction-01-bundle.json) |
| Oral evaluation report, referral closure | [Interaction 3](#9-interaction-3-extractions-and-oral-evaluation-report) | [`interaction-02-bundle.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/interactions/interaction-02/interaction-02-bundle.json) |
| DTR completion, PAS | [Interaction 4](#10-interaction-4-prior-authorization) | [`interaction-03-bundle.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/interactions/interaction-03/interaction-03-bundle.json) |
| Patient notifications | [Patient-facing app](#6-patient-facing-app) | [`interaction-01-bundle.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/interactions/interaction-01/interaction-01-bundle.json) |

Each bundle includes all earlier interactions. To test an interaction, load the bundle before it, create the new resources, and compare with the bundle for that interaction.

---

## 2. Implementation Guides by Interaction

| Interaction | Standards |
|---|---|
| **I1** | Da Vinci CRD, DTR; SMART App Launch; ODE; HL7 Clinical Order Workflows (COW); US Core; Subscriptions Backport. IHE 360X, order only |
| **I2** | ODE; COW; US Core |
| **I3** | ODE; COW; US Core; Subscriptions Backport |
| **I4** | Da Vinci DTR, PAS 2.2.1, PDex 2.2.0; CDex for a payer that takes attachments separately; SMART App Launch |

Out of scope: X12 270/271, 278, 837, 835; image retrieval; provider directory search.

---

## 3. Referral Workflow (COW)

The `ServiceRequest` is the referral and is updated only by the cancer center. The `Task` tracks the dental work and is updated by the dental practice.

| Date | `Task` | `ServiceRequest` | File |
|---|---|---|---|
| 07-06 | `requested`, `referral-sent` | `active` | [`task-360x-dental-referral.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/interactions/interaction-01/task-360x-dental-referral.json) |
| 07-07 | `accepted`, owner Dr. Bellweather | `active` | [`task-360x-dental-referral-accepted.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/interactions/interaction-01/task-360x-dental-referral-accepted.json) |
| 07-09 | `accepted`, dose request in `note` | `active` | [`task-360x-dental-referral-dose-request.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/interactions/interaction-02/task-360x-dental-referral-dose-request.json) |
| 07-14 | `in-progress` | `active` | [`task-360x-dental-referral-in-progress.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/interactions/interaction-03/task-360x-dental-referral-in-progress.json) |
| 07-28, 11:30 | `completed`, `outcome-final` | `active` | [`task-360x-dental-referral-completed.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/interactions/interaction-03/task-360x-dental-referral-completed.json) |
| 07-28, 11:35 | `completed` | `completed` | [`servicerequest-dental-referral-completed.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/interactions/interaction-03/servicerequest-dental-referral-completed.json) |

- The five `Task` files are versions of one resource, `Task/task-360x-dental-referral`. Load in order with `PUT`.
- `Task.output` contains only what the dental practice returns. The radiation dose is not included.
- Bundles contain the latest `Task` version for that interaction. The July 7 and July 14 versions are not in a bundle; load them separately. The Interaction 1 bundle is what the cancer center sends, with the `Task` as `requested`.
- The Interaction 3 bundle carries the referral as `active`. The `completed` referral is in the Interaction 4 bundle.
- COW version: 1.0.0-ballot.

---

## 4. Setup by Role

### 4a. Cancer center / EHR (I1–I4)

1. Load the durable and base files ([section 11](#11-resource-index)).
2. **I1:** Sign [`servicerequest-imrt-order.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/interactions/interaction-01/servicerequest-imrt-order.json). Call the payer's `order-sign` service and display the response. Open the questionnaire and save it with item 4 unanswered.
3. **I1:** Send [`servicerequest-dental-referral.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/interactions/interaction-01/servicerequest-dental-referral.json) and [`task-360x-dental-referral.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/interactions/interaction-01/task-360x-dental-referral.json) with the referenced resources, or send [`OMG_O19-dental-referral-request.hl7`](../hl7v2/uc01-medical-to-dental/interaction-01/OMG_O19-dental-referral-request.hl7) to a 360X bridge.
4. **I2:** Return [`observation-tooth30-radiation-dose.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/interactions/interaction-02/observation-tooth30-radiation-dose.json).
5. **I3:** Receive the oral evaluation report. Set the referral to `completed`.
6. **I4:** Complete the questionnaire from the report. Submit the prior authorization and store the authorization number.

### 4b. Dental practice / PMS (I1–I3)

1. **I1:** Receive the referral and `Task`. Store the referral identifier, `REF-2026-UC01-001`. Set the `Task` to `accepted` with an owner.
2. **I2:** Record the exam (`Procedure`), findings and radiograph reports. Send the dose request as a note on the `Task`. Receive the dose.
3. **I3:** Set the `Task` to `in-progress` at the extractions. Record each extraction by tooth. Send the report. Set the `Task` to `completed`.

Dental findings carry no diagnosis code. `C02.1` on the encounters comes from the referral.

### 4c. Payer (I1, I4)

1. Load [`insplan-ibx-pc65ppo.json`](../fhir-resources/durable/insurance-plans/insplan-ibx-pc65ppo.json), [`plandef-ibx-imrt-pa-rule.json`](../fhir-resources/durable/payer-rules/plan-definitions/plandef-ibx-imrt-pa-rule.json), [`lib-ibx-imrt-pa-logic.json`](../fhir-resources/durable/payer-rules/libraries/lib-ibx-imrt-pa-logic.json) and [`questionnaire-ibx-imrt-pa-dtr.json`](../fhir-resources/durable/payer-rules/questionnaires/questionnaire-ibx-imrt-pa-dtr.json).
2. **I1:** Expose the `order-sign` service in [`cds-hooks-discovery-ibx.json`](../fhir-resources/durable/cds-hooks/cds-hooks-discovery-ibx.json). For `77301` and `77338`, return prior authorization required, with the questionnaire. No sample card is provided.
3. **I4:** Accept the request at `Claim/$submit`: [`claim-imrt-priorauth.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/interactions/interaction-04/claim-imrt-priorauth.json) in a PAS request Bundle. Return [`claimresponse-imrt-priorauth.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/interactions/interaction-04/claimresponse-imrt-priorauth.json) in a PAS response Bundle.
4. **I4:** Make [`eob-imrt-priorauth-ppa.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/interactions/interaction-04/eob-imrt-priorauth-ppa.json) available to John's app.

The rule library is not executable. A fixed response is sufficient.

### 4d. Bridge (I1, optional)

Convert [`OMG_O19-dental-referral-request.hl7`](../hl7v2/uc01-medical-to-dental/interaction-01/OMG_O19-dental-referral-request.hl7) to the ODE referral `ServiceRequest` and `Task`. See [section 7a](#7a-hl7-v2-referral-order).

### 4e. Patient app

See [section 6](#6-patient-facing-app).

---

## 5. Stubs

| Missing partner | Minimum |
|---|---|
| Cancer center | Sends the I1 referral and `Task`; returns the dose; receives the report |
| Dental practice | Updates the `Task` through its versions; returns the oral evaluation report |
| Payer | Fixed CRD response, questionnaire, fixed approval with authorization number |
| Patient app | Displays the three notifications |

---

## 6. Patient-Facing App

1. Create [`subscription-john-smith-referral-status.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/base/subscriptions/subscription-john-smith-referral-status.json) (referral `Task`, dental practice).
2. Display a notification at each status below.
3. Retrieve records through SMART App Launch.

| Date | Notification | Trigger |
|---|---|---|
| 07-07 | "Penn Dental Medicine accepted your referral. Your visit is July 9 at 2:00 PM." | `Task` `accepted` |
| 07-28 | "Penn Dental Medicine sent your oral evaluation report to Fox Chase Cancer Center." | `Task` `outcome-final` |
| 08-04 | "Your radiation treatment is approved." | New prior authorization `ExplanationOfBenefit` from IBX |

- The subscription fires when the `Task` status, business status or output changes. The dose request does not fire it. Display nothing for the start of treatment.
- The approval does not come from the subscription. The app reads it from IBX's Patient Access API.
- The appointment time is in the notification text only. There is no `Appointment` resource.

---

## 7. Interaction 1: Radiation Order, Coverage Requirements and Dental Referral

[Interaction summary](../use-cases/UC01-medical-to-dental-tongue-cancer/interactions/uc01-i1-radiation-order-and-dental-referral.md) · 2026-07-06 to 07-07

### Part A — Full sequence

1. Load durable and base files in one transaction; organizations and endpoints reference each other ([section 11](#11-resource-index)).
2. Sign the IMRT order and receive the CRD response.
3. Open the questionnaire. Save it with item 4 unanswered.
4. Send the referral, `Task` and `Provenance`.
5. Accept the referral.

### Part B — Starting here

Receiving system only: load [`interaction-01-bundle.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/interactions/interaction-01/interaction-01-bundle.json).

### Expected results

- [ ] The CRD response is displayed at order signing.
- [ ] The questionnaire is stored as `in-progress`. Only item 4 is unanswered.
- [ ] The dental practice receives the diagnosis, stage, radiation plan, three medicines and the penicillin allergy.
- [ ] The medicines are shown as reported by John.
- [ ] The cancer center sees the acceptance and the owner.

### Notes

- The referral code is text. No CPT or HCPCS code describes an oral evaluation before radiation.
- The referral does not carry insurance. This is on purpose.
- `occurrencePeriod.end` on the referral, 2026-07-27, is two weeks before the planned start of radiation.

### Resource Index — [`interaction-01/`](../fhir-resources/purpose-built/uc01-medical-to-dental/interactions/interaction-01/)

| File | Type | Purpose |
|---|---|---|
| [`servicerequest-imrt-order.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/interactions/interaction-01/servicerequest-imrt-order.json) | ServiceRequest | IMRT order, `77301` and `77338` |
| [`questionnaireresponse-imrt-pa-dtr.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/interactions/interaction-01/questionnaireresponse-imrt-pa-dtr.json) | QuestionnaireResponse | Questionnaire, `in-progress`, item 4 open |
| [`servicerequest-dental-referral.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/interactions/interaction-01/servicerequest-dental-referral.json) | ServiceRequest | Referral |
| [`task-360x-dental-referral.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/interactions/interaction-01/task-360x-dental-referral.json) | Task | Referral `Task`: `requested`, `referral-sent` |
| [`task-360x-dental-referral-accepted.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/interactions/interaction-01/task-360x-dental-referral-accepted.json) | Task | Referral `Task`, version 2: `accepted`, July 7. Not in a bundle |
| [`provenance-dental-referral.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/interactions/interaction-01/provenance-dental-referral.json) | Provenance | Referral authorship |
| [`encounter-01-imrt-order.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/interactions/interaction-01/encounter-01-imrt-order.json) | Encounter | Radiation oncology visit, July 6 |
| [`list-john-smith-medications.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/interactions/interaction-01/list-john-smith-medications.json) | List | Medication list from John's app |
| [`medrequest-john-smith-lisinopril.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/interactions/interaction-01/medrequest-john-smith-lisinopril.json) | MedicationRequest | Lisinopril 10 mg daily |
| [`medrequest-john-smith-atorvastatin.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/interactions/interaction-01/medrequest-john-smith-atorvastatin.json) | MedicationRequest | Atorvastatin 20 mg daily |
| [`medrequest-john-smith-oxycodone-apap.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/interactions/interaction-01/medrequest-john-smith-oxycodone-apap.json) | MedicationRequest | Oxycodone 5 mg with acetaminophen 325 mg, as needed |
| [`allergyintolerance-john-smith-penicillin.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/interactions/interaction-01/allergyintolerance-john-smith-penicillin.json) | AllergyIntolerance | Penicillin: hives |

### 7a. HL7 v2 referral order

[`OMG_O19-dental-referral-request.hl7`](../hl7v2/uc01-medical-to-dental/interaction-01/OMG_O19-dental-referral-request.hl7) is the referral as a 360X order. [Read the notes first](../hl7v2/uc01-medical-to-dental/interaction-01/OMG_O19-dental-referral-request-QA-notes.md).

- It is the order only. A complete 360X request also carries a clinical document, with the diagnoses, medicines and allergy. For complete packages see [`360x/`](../360x/README.md).
- Segments end with a carriage return.

---

## 8. Interaction 2: Oral Evaluation and Radiation Dose

[Interaction summary](../use-cases/UC01-medical-to-dental-tongue-cancer/interactions/uc01-i2-oral-evaluation-and-radiation-dose.md) · 2026-07-09 to 07-10

### Part A — Continuing from Interaction 1

1. Record the encounter, the exam (`Procedure`), findings and radiograph reports.
2. Add the dose request to `Task.note`.
3. Return the dose.

### Part B — Starting here

Load [`interaction-01-bundle.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/interactions/interaction-01/interaction-01-bundle.json), then [`task-360x-dental-referral-accepted.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/interactions/interaction-01/task-360x-dental-referral-accepted.json). [`interaction-02-delta-bundle.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/interactions/interaction-02/interaction-02-delta-bundle.json) holds only the ten records of this interaction.

### Expected results

- [ ] The cancer center displays the dose request with its author and time.
- [ ] The dental practice displays 52 Gy for tooth #30, marked as an estimate.
- [ ] Each dental finding shows its tooth number and no diagnosis code.

### Resource Index — [`interaction-02/`](../fhir-resources/purpose-built/uc01-medical-to-dental/interactions/interaction-02/)

| File | Type | Purpose |
|---|---|---|
| [`encounter-02-dental-exam.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/interactions/interaction-02/encounter-02-dental-exam.json) | Encounter | Oral evaluation, July 9 |
| [`procedure-john-comprehensive-evaluation.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/interactions/interaction-02/procedure-john-comprehensive-evaluation.json) | Procedure | Oral evaluation, `D0150` |
| [`condition-tooth4-caries.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/interactions/interaction-02/condition-tooth4-caries.json) | Condition | Tooth #4: deep caries, periapical infection |
| [`condition-tooth30-periodontitis.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/interactions/interaction-02/condition-tooth30-periodontitis.json) | Condition | Tooth #30: advanced periodontitis |
| [`condition-tooth17-impaction.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/interactions/interaction-02/condition-tooth17-impaction.json) | Condition | Tooth #17: full bony impaction |
| [`diagnosticreport-periapical.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/interactions/interaction-02/diagnosticreport-periapical.json) | DiagnosticReport | Periapical radiograph, #4 (`D0220`) |
| [`diagnosticreport-periapical-tooth30.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/interactions/interaction-02/diagnosticreport-periapical-tooth30.json) | DiagnosticReport | Periapical radiograph, #30 (`D0230`) |
| [`diagnosticreport-panoramic.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/interactions/interaction-02/diagnosticreport-panoramic.json) | DiagnosticReport | Panoramic radiograph |
| [`task-360x-dental-referral-dose-request.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/interactions/interaction-02/task-360x-dental-referral-dose-request.json) | Task | Referral `Task`, version 3: dose request in `note` |
| [`observation-tooth30-radiation-dose.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/interactions/interaction-02/observation-tooth30-radiation-dose.json) | Observation | 52 Gy expected at tooth #30, `preliminary` |

---

## 9. Interaction 3: Extractions and Oral Evaluation Report

[Interaction summary](../use-cases/UC01-medical-to-dental-tongue-cancer/interactions/uc01-i3-extractions-and-oral-evaluation-report.md) · 2026-07-14 to 07-28

### Part A — Continuing from Interaction 2

1. Set the `Task` to `in-progress`. Record both extractions.
2. Record the healing check.
3. Send the report. Set the `Task` to `completed`.
4. Cancer center: set the referral to `completed`.

### Part B — Starting here

Load [`interaction-02-bundle.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/interactions/interaction-02/interaction-02-bundle.json). Cancer center only: load [`interaction-03-bundle.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/interactions/interaction-03/interaction-03-bundle.json) and close the referral.

### Expected results

- [ ] The cancer center displays the report, its outcome (`findings-treatment-complete`) and the healing findings.
- [ ] The report does not state that John may start radiation.
- [ ] `Task` is `completed` and the referral is still `active` until the cancer center changes it.

### Resource Index — [`interaction-03/`](../fhir-resources/purpose-built/uc01-medical-to-dental/interactions/interaction-03/)

| File | Type | Purpose |
|---|---|---|
| [`task-360x-dental-referral-in-progress.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/interactions/interaction-03/task-360x-dental-referral-in-progress.json) | Task | Referral `Task`, version 4: `in-progress`, July 14. Not in a bundle |
| [`encounter-03-extractions.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/interactions/interaction-03/encounter-03-extractions.json) | Encounter | Extractions, July 14 |
| [`procedure-extraction-tooth4.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/interactions/interaction-03/procedure-extraction-tooth4.json) | Procedure | Extraction, tooth #4, `D7210` |
| [`procedure-extraction-tooth30.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/interactions/interaction-03/procedure-extraction-tooth30.json) | Procedure | Extraction, tooth #30, `D7210` |
| [`encounter-05-healing-check.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/interactions/interaction-03/encounter-05-healing-check.json) | Encounter | Healing check, July 28 |
| [`observation-extraction-sites.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/interactions/interaction-03/observation-extraction-sites.json) | Observation | Extraction sites: closed |
| [`observation-exposed-bone.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/interactions/interaction-03/observation-exposed-bone.json) | Observation | Exposed bone: `false` |
| [`observation-active-oral-infection.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/interactions/interaction-03/observation-active-oral-infection.json) | Observation | Active oral infection: `false` |
| [`diagnosticreport-oral-evaluation.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/interactions/interaction-03/diagnosticreport-oral-evaluation.json) | DiagnosticReport | Oral evaluation report |
| [`provenance-oral-evaluation-report.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/interactions/interaction-03/provenance-oral-evaluation-report.json) | Provenance | Report authorship |
| [`task-360x-dental-referral-completed.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/interactions/interaction-03/task-360x-dental-referral-completed.json) | Task | Referral `Task`, version 5: `completed` |
| [`servicerequest-dental-referral-completed.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/interactions/interaction-03/servicerequest-dental-referral-completed.json) | ServiceRequest | Referral as closed by the cancer center. In the Interaction 4 bundle |

---

## 10. Interaction 4: Prior Authorization

[Interaction summary](../use-cases/UC01-medical-to-dental-tongue-cancer/interactions/uc01-i4-prior-authorization.md) · 2026-07-29 to 08-04

### Part A — Continuing from Interaction 3

1. Answer item 4 of the questionnaire with the oral evaluation report. Set it to `completed`.
2. Build the PAS request Bundle: [`claim-imrt-priorauth.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/interactions/interaction-04/claim-imrt-priorauth.json) first, then every resource it references. Submit it to `Claim/$submit`.
3. Return the approval.
4. Show the decision in John's app.

### Part B — Starting here

Load [`interaction-03-bundle.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/interactions/interaction-03/interaction-03-bundle.json). Payer only: also load [`claim-imrt-priorauth.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/interactions/interaction-04/claim-imrt-priorauth.json) and its referenced resources from [`interaction-04-bundle.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/interactions/interaction-04/interaction-04-bundle.json).

### Expected results

- [ ] Item 4 points to `DiagnosticReport/diagnosticreport-oral-evaluation`.
- [ ] The payer opens all five attachments.
- [ ] Both services are approved. The authorization number, `IBX-PA-20260804-001`, is stored.
- [ ] John's app displays the approval.

### Notes

- No PAS Bundle is provided. [`interaction-04-bundle.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/interactions/interaction-04/interaction-04-bundle.json) loads a test server; it is not the request.
- The request is for IMRT only. The dental procedures are not on it.
- `Claim.supportingInfo` points to the attachments. For a payer that takes attachments separately, send the same files with CDex `$submit-attachment`, matched on the control number (`ATT-UC01-001` to `ATT-UC01-005`).
- X12 codes on the request: `HS` (health services review), `I` (initial), `6` (radiation therapy). Place of service `22`, outpatient hospital.
- The request names the planning codes. Whether treatment delivery must be on it, and with which 2026 code, is [not confirmed](../use-cases/UC01-medical-to-dental-tongue-cancer/UC01-Medical-to-Dental-Tongue-Cancer.md#7-open-items).

### Resource Index — [`interaction-04/`](../fhir-resources/purpose-built/uc01-medical-to-dental/interactions/interaction-04/)

| File | Type | Purpose |
|---|---|---|
| [`questionnaireresponse-imrt-pa-dtr-completed.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/interactions/interaction-04/questionnaireresponse-imrt-pa-dtr-completed.json) | QuestionnaireResponse | Questionnaire, `completed`. Same resource as in Interaction 1 |
| [`documentreference-oral-evaluation-report.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/interactions/interaction-04/documentreference-oral-evaluation-report.json) | DocumentReference | The oral evaluation report as an attachment |
| [`claim-imrt-priorauth.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/interactions/interaction-04/claim-imrt-priorauth.json) | Claim | Prior authorization request |
| [`claimresponse-imrt-priorauth.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/interactions/interaction-04/claimresponse-imrt-priorauth.json) | ClaimResponse | Approval |
| [`eob-imrt-priorauth-ppa.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/interactions/interaction-04/eob-imrt-priorauth-ppa.json) | ExplanationOfBenefit | The decision for John's app |

---

## 11. Resource Index

Load order: durable and base in one transaction, then interactions in sequence. Or load one bundle, which includes everything up to that interaction.

| Bundle | Resources | New |
|---|---:|---:|
| [`interaction-01-bundle.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/interactions/interaction-01/interaction-01-bundle.json) | 50 | — |
| [`interaction-02-bundle.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/interactions/interaction-02/interaction-02-bundle.json) | 59 | 9 |
| [`interaction-03-bundle.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/interactions/interaction-03/interaction-03-bundle.json) | 68 | 9 |
| [`interaction-04-bundle.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/interactions/interaction-04/interaction-04-bundle.json) | 72 | 4 |

All entries use `PUT`. Load one use case per server or partition; some use cases share resource ids.

### Durable — [`../fhir-resources/durable/`](../fhir-resources/durable/)

| File | Type | Purpose |
|---|---|---|
| [`org-fccc.json`](../fhir-resources/durable/organizations/org-fccc.json) | Organization | Fox Chase Cancer Center |
| [`org-penndental.json`](../fhir-resources/durable/organizations/org-penndental.json) | Organization | Penn Dental Medicine |
| [`org-ibx.json`](../fhir-resources/durable/organizations/org-ibx.json) | Organization | Independence Blue Cross |
| [`org-schuylkill-bend-family-medicine.json`](../fhir-resources/durable/organizations/org-schuylkill-bend-family-medicine.json) | Organization | Primary care practice (synthetic) |
| [`pract-whitfield.json`](../fhir-resources/durable/practitioners/pract-whitfield.json) | Practitioner | Dr. Whitfield, radiation oncologist |
| [`pract-bellweather.json`](../fhir-resources/durable/practitioners/pract-bellweather.json) | Practitioner | Dr. Bellweather, oral medicine |
| [`pract-nandakumar.json`](../fhir-resources/durable/practitioners/pract-nandakumar.json) | Practitioner | Priya Nandakumar, medical physicist |
| [`pract-osei.json`](../fhir-resources/durable/practitioners/pract-osei.json) | Practitioner | Dr. Osei, surgical oncologist |
| [`pract-feldstrand.json`](../fhir-resources/durable/practitioners/pract-feldstrand.json) | Practitioner | Dr. Feldstrand, primary care physician |
| [`pract-calloway.json`](../fhir-resources/durable/practitioners/pract-calloway.json) | Practitioner | Dr. Calloway, otolaryngologist |
| [`loc-fccc-radonc.json`](../fhir-resources/durable/locations/loc-fccc-radonc.json) | Location | Fox Chase radiation oncology |
| [`loc-penndental.json`](../fhir-resources/durable/locations/loc-penndental.json) | Location | Penn Dental Medicine |
| [`endpoint-fccc.json`](../fhir-resources/durable/endpoints/endpoint-fccc.json) | Endpoint | Fox Chase endpoint |
| [`endpoint-penndental.json`](../fhir-resources/durable/endpoints/endpoint-penndental.json) | Endpoint | Penn Dental endpoint |
| [`endpoint-ibx.json`](../fhir-resources/durable/endpoints/endpoint-ibx.json) | Endpoint | IBX endpoint |
| [`insplan-ibx-pc65ppo.json`](../fhir-resources/durable/insurance-plans/insplan-ibx-pc65ppo.json) | InsurancePlan | Plan and benefits |
| [`plandef-ibx-imrt-pa-rule.json`](../fhir-resources/durable/payer-rules/plan-definitions/plandef-ibx-imrt-pa-rule.json) | PlanDefinition | Prior authorization rule for IMRT |
| [`lib-ibx-imrt-pa-logic.json`](../fhir-resources/durable/payer-rules/libraries/lib-ibx-imrt-pa-logic.json) | Library | Rule logic (description only) |
| [`questionnaire-ibx-imrt-pa-dtr.json`](../fhir-resources/durable/payer-rules/questionnaires/questionnaire-ibx-imrt-pa-dtr.json) | Questionnaire | Questionnaire, six items |
| [`cds-hooks-discovery-ibx.json`](../fhir-resources/durable/cds-hooks/cds-hooks-discovery-ibx.json) | CDS Hooks service description | `order-sign` service description |

### Base — [`base/`](../fhir-resources/purpose-built/uc01-medical-to-dental/base/)

| File | Type | Purpose |
|---|---|---|
| [`patient-john-smith.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/base/patients/patient-john-smith.json) | Patient | John Smith |
| [`coverage-john-smith.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/base/coverage/coverage-john-smith.json) | Coverage | IBX Personal Choice 65 PPO |
| [`consent-john-smith-hie.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/base/consent/consent-john-smith-hie.json) | Consent | Consent to exchange data |
| [`subscription-john-smith-referral-status.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/base/subscriptions/subscription-john-smith-referral-status.json) | Subscription | Notifications for John's app |
| [`condition-john-smith-tongue-cancer.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/base/conditions/condition-john-smith-tongue-cancer.json) | Condition | Cancer of the tongue, `C02.1`, stage IVA |
| [`condition-john-smith-neck-nodes.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/base/conditions/condition-john-smith-neck-nodes.json) | Condition | Neck nodes, `C77.0` |
| [`condition-john-smith-cancer-pain.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/base/conditions/condition-john-smith-cancer-pain.json) | Condition | Cancer pain, `G89.3` |
| [`condition-john-smith-hypertension.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/base/conditions/condition-john-smith-hypertension.json) | Condition | Hypertension, `I10` |
| [`condition-john-smith-hyperlipidemia.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/base/conditions/condition-john-smith-hyperlipidemia.json) | Condition | Hyperlipidemia, `E78.5` |
| [`condition-john-smith-former-smoker.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/base/conditions/condition-john-smith-former-smoker.json) | Condition | Former smoker, `Z87.891` |
| [`observation-john-smith-cancer-stage.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/base/observations/observation-john-smith-cancer-stage.json) | Observation | Stage IVA; T3, N2b, M0 |
| [`documentreference-pathology.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/base/documents/documentreference-pathology.json) | DocumentReference | Pathology report |
| [`documentreference-imaging.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/base/documents/documentreference-imaging.json) | DocumentReference | Imaging report |
| [`documentreference-tumor-board.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/base/documents/documentreference-tumor-board.json) | DocumentReference | Tumor board note |
| [`role-whitfield.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/base/practitioner-roles/role-whitfield.json) | PractitionerRole | Dr. Whitfield at Fox Chase |
| [`role-bellweather.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/base/practitioner-roles/role-bellweather.json) | PractitionerRole | Dr. Bellweather at Penn Dental |
| [`role-nandakumar.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/base/practitioner-roles/role-nandakumar.json) | PractitionerRole | Priya Nandakumar at Fox Chase |
| [`role-osei.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/base/practitioner-roles/role-osei.json) | PractitionerRole | Dr. Osei at Fox Chase |
| [`role-feldstrand.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/base/practitioner-roles/role-feldstrand.json) | PractitionerRole | Dr. Feldstrand at the primary care practice |
| [`role-calloway.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/base/practitioner-roles/role-calloway.json) | PractitionerRole | Dr. Calloway at Fox Chase |

---

## 12. Clinical Review

Clinical content needs review by a head and neck oncologist and a dentist. Questions are listed under [Open Items](../use-cases/UC01-medical-to-dental-tongue-cancer/UC01-Medical-to-Dental-Tongue-Cancer.md#7-open-items) in the use case.
