# UC03 Companion Guide — Dental Referral for a Child with Type 1 Diabetes

**Status:** Interactions 1–5 built in FHIR R4. No HL7 v2, no 360X and no DICOM.

| Role | Organization |
|---|---|
| Patient | Timothy Jones, 7, New Haven, CT |
| Referring | Dr. Laura Smith, Northeast Medical Group – Pediatrics |
| Receiving | Dr. David Watson, Cornell Scott-Hill Health Center |
| Routing | Connie, Connecticut's health information exchange (HIE) |
| Dental plan | CTDHP, run by BeneCare: directory, referrals, prior authorization intake |
| Payer | Gainwell Technologies: prior authorization decision, claims |
| Also receives a report | Endocrinologist, Yale Children's Diabetes Program |

Coverage is HUSKY B, Connecticut's CHIP. The prior authorization rule, questionnaire and decision are synthetic.

See also: [use case](../use-cases/UC03-pediatric-referral/UC03-Pediatric-Referral.md), [interactions](../use-cases/UC03-pediatric-referral/interactions/README.md), [readiness checklist](UC03-readiness-checklist.md), [stakeholder matrix](stakeholder-matrix.md).

---

## 0. Business Overview

- **I1:** At a well-child visit the pediatrician finds gingivitis in a child with Type 1 diabetes who has never seen a dentist. The referral goes through Connie. The first appointment is three months away.
- **I2:** A week before the visit, his medical records go to the dentist through Connie.
- **I3:** The dentist finds periodontitis and orders scaling and root planing. The request for prior authorization goes to the plan the same day. It is approved September 2.
- **I4:** The dentist reports to the pediatrician and the endocrinologist. The referral closes.
- **I5:** The claim data has the three completed services.

---

## 1. Testing One Part

| To test | Go to | Load first |
|---|---|---|
| Referral through an HIE | [Interaction 1](#7-interaction-1-oral-health-assessment-and-dental-referral) | `durable/`, `base/` |
| Provider directory (Plan-Net) | [Interaction 1](#7-interaction-1-oral-health-assessment-and-dental-referral) | `durable/`, `base/` |
| Records before a visit (CDex) | [Interaction 2](#8-interaction-2-medical-records-before-the-visit) | [`interaction-01-bundle.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-01/interaction-01-bundle.json) |
| CRD, DTR, PAS | [Interaction 3](#9-interaction-3-dental-visit-and-prior-authorization) | [`interaction-02-bundle.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-02/interaction-02-bundle.json) |
| Radiographs by reference (ARex) | [Interaction 3](#9-interaction-3-dental-visit-and-prior-authorization) | [`interaction-02-bundle.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-02/interaction-02-bundle.json) |
| Two reports, two recipients | [Interaction 4](#10-interaction-4-reports-to-both-doctors) | [`interaction-03-bundle.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-03/interaction-03-bundle.json) |
| Claim data | [Interaction 5](#11-interaction-5-claim-data) | [`interaction-04-bundle.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-04/interaction-04-bundle.json) |
| Notifications to a parent | [Patient-facing app](#6-patient-facing-app) | [`interaction-01-bundle.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-01/interaction-01-bundle.json) |

Each bundle includes all earlier interactions. The plan's rule files are first in the Interaction 3 bundle; for CRD and DTR, load them as well ([section 12](#12-resource-index)). To test an interaction, load the bundle before it, create the new resources, and compare with the bundle for that interaction.

---

## 2. Implementation Guides by Interaction

| Interaction | Standards |
|---|---|
| **I1** | ODE; HL7 Clinical Order Workflows (COW); US Core; Da Vinci PDex Plan-Net; Subscriptions Backport; SMART App Launch |
| **I2** | Da Vinci CDex 2.0.0; US Core |
| **I3** | Da Vinci CRD, DTR, PAS 2.2.1; ARex 0.2.0; SMART App Launch; ODE; COW; US Core |
| **I4** | Da Vinci CDex 2.0.0; ODE; COW; Subscriptions Backport; SMART App Launch |
| **I5** | FHIR R4 `ExplanationOfBenefit`, no profile |

CDex: the records and reports are sent without a request. The `Task`s declare no CDex profile.

Out of scope: X12 270/271, 278, 837D, 835.

---

## 3. Referral Workflow (COW)

The `ServiceRequest` is the referral and is updated only by the pediatric practice. The `Task` tracks the dental work and is updated by the dental practice.

| Date | `Task` | `ServiceRequest` | File |
|---|---|---|---|
| 05-14 | `requested`, `referral-sent` | `active` | [`task-referral-tracking.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-01/task-referral-tracking.json) |
| 05-19 | `accepted`, `appointment-booked`, owner Dr. Watson | `active` | [`task-referral-tracking-accepted.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-01/task-referral-tracking-accepted.json) |
| 08-13, 09:05 | `in-progress`, `appointment-booked` | `active` | [`task-referral-tracking-inprogress.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-03/task-referral-tracking-inprogress.json) |
| 08-13, 11:07 | `completed`, `outcome-final` | `active` | [`task-referral-tracking-completed.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-04/task-referral-tracking-completed.json) |
| After that | `completed` | `completed` | [`servicerequest-referral-completed.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-04/servicerequest-referral-completed.json) |

- The four `Task` files are versions of one resource, `Task/task-referral-tracking`. Load in order with `PUT`.
- Bundles contain the latest version for that interaction, with one exception: the Interaction 1 bundle has the `Task` as sent, `requested`. The accepted version is in the Interaction 2 bundle.
- The Interaction 4 bundle carries the referral as `active`. The `completed` referral is in the Interaction 5 bundle.
- Four other `Task` resources track other work: the records delivery (I2), the prior authorization (I3) and the two report deliveries (I4).
- COW version: 1.0.0-ballot.

---

## 4. Setup by Role

### 4a. Pediatric practice / EHR (I1, I2, I4)

1. Load the durable and base files ([section 12](#12-resource-index)).
2. **I1:** Send [`servicerequest-referral.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-01/servicerequest-referral.json) and [`task-referral-tracking.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-01/task-referral-tracking.json) with the referenced resources to Connie. Do not call CRD.
3. **I2:** Send [`bundle-preencounter-records.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-02/bundle-preencounter-records.json) to Connie. Track it with [`task-records-delivery.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-02/task-records-delivery.json).
4. **I4:** Receive the report. Set the referral to `completed`.

### 4b. HIE (I1–I4)

1. Accept each message, deliver it to its recipient, and do not change the content.
2. Record the routing: [`auditevent-records-routing.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-02/auditevent-records-routing.json) is an example.
3. **I1:** Route the referral to BeneCare, then to the dental practice.
4. **I3:** Route the prior authorization to BeneCare and Gainwell, and the answer back.
5. **I4:** Route two reports to two organizations.

### 4c. Dental practice / PMS (I1–I5)

1. **I1:** Receive the referral and `Task`. Store the referral identifier, `REF-2026-UC03-001`. Set the `Task` to `accepted` with an owner. Book the visit.
2. **I2:** Receive the records. Store them as separate resources.
3. **I3:** Set the `Task` to `in-progress` and the appointment to `fulfilled`. Record the visit. Sign [`servicerequest-srp-order.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-03/servicerequest-srp-order.json), complete the questionnaire, and submit the request. Serve the two images.
4. **I4:** Send both reports. When both are delivered, set the referral `Task` to `completed`.
5. **I5:** Prepare the claim data.

The dental diagnosis carries no diagnosis code.

### 4d. Dental plan and payer (I1, I3, I5)

BeneCare and Gainwell can be played by one system.

1. **I1, BeneCare:** Answer the directory search with [`hs-cornell-scott-pediatric-dental.json`](../fhir-resources/durable/healthcare-services/hs-cornell-scott-pediatric-dental.json) and [`role-watson.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/base/practitioner-roles/role-watson.json).
2. **I3:** Expose the `order-sign` service in [`cds-hooks-discovery-ctdhp.json`](../fhir-resources/durable/cds-hooks/cds-hooks-discovery-ctdhp.json). For `D4341`, return prior authorization required, with [`questionnaire-ctdhp-d4341-pa-dtr.json`](../fhir-resources/durable/payer-rules/questionnaires/questionnaire-ctdhp-d4341-pa-dtr.json). No sample card is provided.
3. **I3, BeneCare:** Take in the request at `Claim/$submit` and pass it to Gainwell.
4. **I3, Gainwell:** Retrieve the images from [`arex-manifest-pa-radiographs.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-03/arex-manifest-pa-radiographs.json). Return [`claimresponse-d4341-priorauth.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-03/claimresponse-d4341-priorauth.json) in a PAS response Bundle.
5. **I5, Gainwell:** Receive the claim data.

A fixed response is sufficient.

### 4e. Endocrinology practice / EHR (I4)

Receive the report and the flag. The practice has no earlier record of the referral.

### 4f. Patient app

See [section 6](#6-patient-facing-app).

---

## 5. Stubs

| Missing partner | Minimum |
|---|---|
| Pediatric practice | Sends the I1 referral and `Task` and the I2 records; receives the report |
| HIE | Accepts a message, forwards it, records the routing |
| Dental practice | Updates the `Task` through its versions; sends the request, the images and the two reports |
| Dental plan and payer | Fixed directory entry, CRD response, questionnaire, and approval with authorization number |
| Endocrinology practice | Receives one report |
| Patient app | Displays the three notifications |

---

## 6. Patient-Facing App

Timothy is a minor. The parent uses the app and receives the notifications.

1. Create [`subscription-timothy-referral-status.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/base/subscriptions/subscription-timothy-referral-status.json) (referral `Task`).
2. Display a notification at each status below.
3. Retrieve records through SMART App Launch, with the parent as proxy.

| Date | Notification | Trigger |
|---|---|---|
| 05-14 | "Dental referral created for Timothy." | `Task` `requested` |
| 05-19 | "Dental appointment confirmed: August 13 with Dr. Watson." | `Task` `accepted`, `appointment-booked` |
| 08-13 | "Timothy's dental visit summary and care plan are available." | `Task` `completed`, `outcome-final` |

Display nothing for the records (I2), the start of the visit, the prior authorization (I3), the delivery of the reports (I4) or the claim data (I5).

---

## 7. Interaction 1: Oral Health Assessment and Dental Referral

[Interaction summary](../use-cases/UC03-pediatric-referral/interactions/uc03-i1-checkup-finds-something-else.md) · 2026-05-14 to 05-19

### Part A — Full sequence

1. Load durable and base files in one transaction. `cds-hooks-discovery-ctdhp.json` is not a FHIR resource; leave it out ([section 12](#12-resource-index)).
2. Record the visit, the findings and the flag.
3. Search BeneCare's directory for a pediatric dentist who takes HUSKY B and accepts new patients.
4. Send the referral, `Task` and `Provenance` through Connie.
5. Accept the referral and book the visit.

### Part B — Starting here

Receiving system only: load [`interaction-01-bundle.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-01/interaction-01-bundle.json).

### Expected results

- [ ] The dental practice receives the referral from Connie, with `REF-2026-UC03-001`.
- [ ] The diabetes flag, insulin, CGM, pump and oral health assessment are displayed.
- [ ] The insulin is shown as reported by the family.
- [ ] The pediatric practice sees the acceptance, the owner and the appointment.
- [ ] No CRD call is made.

### Notes

- The referral carries `K05.00`, coded by the pediatrician.
- The insulin, the devices, the oral health assessment and the tobacco smoke finding have text and no code.
- The Interaction 1 bundle also has the appointment, booked May 19.

### Resource Index — [`interaction-01/`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-01/)

| File | Type | Purpose |
|---|---|---|
| [`servicerequest-referral.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-01/servicerequest-referral.json) | ServiceRequest | Referral, `REF-2026-UC03-001` |
| [`task-referral-tracking.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-01/task-referral-tracking.json) | Task | Referral `Task`: `requested`, `referral-sent` |
| [`task-referral-tracking-accepted.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-01/task-referral-tracking-accepted.json) | Task | Referral `Task`, version 2: `accepted`, May 19. In the Interaction 2 bundle |
| [`appointment-dental.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-01/appointment-dental.json) | Appointment | Dental visit, booked for August 13 |
| [`encounter-01-well-child.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-01/encounter-01-well-child.json) | Encounter | Well-child visit, May 14 |
| [`observation-oral-health-assessment.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-01/observation-oral-health-assessment.json) | Observation | Oral health assessment: gingivitis, tooth loss, pain, no dental home |
| [`documentreference-oral-health-assessment.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-01/documentreference-oral-health-assessment.json) | DocumentReference | The same assessment as a text note |
| [`observation-tobacco-smoke.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-01/observation-tobacco-smoke.json) | Observation | Tobacco smoke at home, as text |
| [`condition-k05-00-gingivitis.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-01/condition-k05-00-gingivitis.json) | Condition | Gingivitis, `K05.00` |
| [`condition-z77-22-tobacco.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-01/condition-z77-22-tobacco.json) | Condition | Tobacco smoke exposure, `Z77.22` |
| [`flag-diabetes-perio-risk.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-01/flag-diabetes-perio-risk.json) | Flag | Diabetes raises periodontal risk |
| [`provenance-referral.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-01/provenance-referral.json) | Provenance | Dr. Smith as author, Connie as transmitter |

---

## 8. Interaction 2: Medical Records Before the Visit

[Interaction summary](../use-cases/UC03-pediatric-referral/interactions/uc03-i2-records-before-visit.md) · 2026-08-06

### Part A — Continuing from Interaction 1

1. Send the records to Connie.
2. Deliver them to the dental practice. Record the routing.
3. Set the delivery `Task` to `completed`.

### Part B — Starting here

Load [`interaction-01-bundle.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-01/interaction-01-bundle.json), then [`task-referral-tracking-accepted.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-01/task-referral-tracking-accepted.json). Dental practice only: receive [`bundle-preencounter-records.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-02/bundle-preencounter-records.json).

### Expected results

- [ ] The dental practice stores 11 separate resources, not a document.
- [ ] Records already received with the referral are updated, not duplicated.
- [ ] The care team is displayed.
- [ ] The referral `Task` does not change.
- [ ] The parent is not notified.

### Resource Index — [`interaction-02/`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-02/)

| File | Type | Purpose |
|---|---|---|
| [`bundle-preencounter-records.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-02/bundle-preencounter-records.json) | Bundle | The records: 11 resources, type `collection` |
| [`task-records-delivery.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-02/task-records-delivery.json) | Task | Tracks the delivery. Not the referral `Task` |
| [`provenance-records-delivery.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-02/provenance-records-delivery.json) | Provenance | Dr. Smith as author, Connie as transmitter |
| [`auditevent-records-routing.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-02/auditevent-records-routing.json) | AuditEvent | Routing by Connie |

---

## 9. Interaction 3: Dental Visit and Prior Authorization

[Interaction summary](../use-cases/UC03-pediatric-referral/interactions/uc03-i3-three-months-later.md) · 2026-08-13, approved 09-02

### Part A — Continuing from Interaction 2

1. Set the `Task` to `in-progress` and the appointment to `fulfilled`. Record the visit, findings, diagnosis, radiograph report and procedures.
2. Sign the order for scaling and root planing and receive the CRD response.
3. Complete the questionnaire from the record.
4. Build the PAS request Bundle: [`claim-d4341-priorauth.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-03/claim-d4341-priorauth.json) first, then every resource it references. Submit it to `Claim/$submit`.
5. Payer: retrieve the two images from the manifest.
6. Return the approval.

### Part B — Starting here

Load [`interaction-02-bundle.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-02/interaction-02-bundle.json) and the plan's [questionnaire](../fhir-resources/durable/payer-rules/questionnaires/questionnaire-ctdhp-d4341-pa-dtr.json), [rule](../fhir-resources/durable/payer-rules/plan-definitions/plandef-ctdhp-d4341-pa-rule.json) and [library](../fhir-resources/durable/payer-rules/libraries/lib-ctdhp-d4341-pa-logic.json). Payer only: also load [`claim-d4341-priorauth.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-03/claim-d4341-priorauth.json) and its referenced resources from [`interaction-03-bundle.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-03/interaction-03-bundle.json).

### Expected results

- [ ] The CRD response is displayed at order signing.
- [ ] The diagnosis is text, with no code.
- [ ] The payer opens the risk assessment, the questionnaire, the radiograph report and both images.
- [ ] One approval covers both quadrants, named in `disposition`. The authorization number, `CT-HUSKYB-PA-2026-00318`, is stored.
- [ ] The order is still `active`. There is no `Procedure` for `D4341`.
- [ ] The parent is not notified.

### Notes

- No PAS Bundle is provided. [`interaction-03-bundle.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-03/interaction-03-bundle.json) loads a test server; it is not the request.
- HL7's validator reports `D4341` on the request as an error. The PAS value set leaves out CDT codes; the code stays.
- X12 codes on the request: `HS` (health services review), `I` (initial), `24` (periodontics). Place of service `50`, Federally Qualified Health Center.
- Both ARex entries use one sample image, [`radiograph-pa-bitewing.png`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-03/arex-payloads/radiograph-pa-bitewing.png). It is not Timothy's, and it does not show the findings. See [`ATTRIBUTION.md`](../fhir-resources/sample-images/ATTRIBUTION.md). Serve it at the addresses in the entries.
- The manifest requires an access token for the images.
- The ARex signature is a placeholder.

### Resource Index — [`interaction-03/`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-03/)

| File | Type | Purpose |
|---|---|---|
| [`task-referral-tracking-inprogress.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-03/task-referral-tracking-inprogress.json) | Task | Referral `Task`, version 3: `in-progress` |
| [`appointment-dental-fulfilled.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-03/appointment-dental-fulfilled.json) | Appointment | The appointment, `fulfilled`. Same resource as in Interaction 1 |
| [`encounter-03-dental-eval.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-03/encounter-03-dental-eval.json) | Encounter | First dental visit, August 13. The number in the name is the interaction |
| [`observation-periodontal-findings.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-03/observation-periodontal-findings.json) | Observation | Pockets, bleeding, attachment loss, bone loss |
| [`observation-tooth-development.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-03/observation-tooth-development.json) | Observation | Baby and adult teeth present |
| [`condition-periodontitis.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-03/condition-periodontitis.json) | Condition | Aggressive periodontitis, localized, slight; text, no code |
| [`diagnosticreport-perio-risk-assessment.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-03/diagnosticreport-perio-risk-assessment.json) | DiagnosticReport | Periodontal risk assessment |
| [`diagnosticreport-bitewings.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-03/diagnosticreport-bitewings.json) | DiagnosticReport | Bitewing report |
| [`procedure-d0150-comprehensive-eval.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-03/procedure-d0150-comprehensive-eval.json) | Procedure | Comprehensive oral evaluation, `D0150` |
| [`procedure-d0272-bitewings.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-03/procedure-d0272-bitewings.json) | Procedure | Two bitewings, `D0272` |
| [`procedure-d1330-oral-hygiene.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-03/procedure-d1330-oral-hygiene.json) | Procedure | Oral hygiene instructions, `D1330` |
| [`communication-oral-hygiene-education.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-03/communication-oral-hygiene-education.json) | Communication | What was taught, to Timothy and his grandmother |
| [`servicerequest-srp-order.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-03/servicerequest-srp-order.json) | ServiceRequest | Order for scaling and root planing, `D4341`, two quadrants |
| [`questionnaireresponse-srp-pa-dtr.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-03/questionnaireresponse-srp-pa-dtr.json) | QuestionnaireResponse | Completed questionnaire |
| [`claim-d4341-priorauth.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-03/claim-d4341-priorauth.json) | Claim | Prior authorization request |
| [`arex-manifest-pa-radiographs.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-03/arex-manifest-pa-radiographs.json) | List | ARex manifest, available until September 12 |
| [`arex-entry-pa-bitewing-right.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-03/arex-entry-pa-bitewing-right.json) | DocumentReference | ARex entry, right bitewing |
| [`arex-entry-pa-bitewing-left.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-03/arex-entry-pa-bitewing-left.json) | DocumentReference | ARex entry, left bitewing |
| [`arex-provenance-pa-radiographs.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-03/arex-provenance-pa-radiographs.json) | Provenance | ARex signature (placeholder) |
| [`task-srp-pa-tracking.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-03/task-srp-pa-tracking.json) | Task | Tracks the prior authorization. Not the referral `Task` |
| [`claimresponse-d4341-priorauth.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-03/claimresponse-d4341-priorauth.json) | ClaimResponse | Approval, September 2 |

---

## 10. Interaction 4: Reports to Both Doctors

[Interaction summary](../use-cases/UC03-pediatric-referral/interactions/uc03-i4-telling-both-doctors.md) · 2026-08-13

### Part A — Continuing from Interaction 3

1. Send both reports to Connie at the same time.
2. Deliver one to the pediatric practice and one to the endocrinology practice. Record the routing of each.
3. Set the referral `Task` to `completed`.
4. Pediatric practice: set the referral to `completed`.

### Part B — Starting here

Load [`interaction-03-bundle.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-03/interaction-03-bundle.json). Pediatric practice only: load [`interaction-04-bundle.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-04/interaction-04-bundle.json) and close the referral.

### Expected results

- [ ] Each doctor receives one report, and not the other's.
- [ ] The endocrinology practice displays the flag and the request to review HbA1c.
- [ ] Both reports say that the scaling and root planing is planned, not done.
- [ ] `Task` is `completed` and the referral is still `active` until the pediatric practice changes it.
- [ ] The parent is notified once.

### Notes

- Interactions 4 and 5 happen before the approval of September 2. Their bundles include it, because each bundle builds on the one before.
- The two flags are separate resources: diabetes to periodontal risk (I1), and periodontitis to glycemic control (I4).

### Resource Index — [`interaction-04/`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-04/)

| File | Type | Purpose |
|---|---|---|
| [`clinicalimpression-summary-pediatrician.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-04/clinicalimpression-summary-pediatrician.json) | ClinicalImpression | Report to Dr. Smith |
| [`clinicalimpression-summary-endocrinologist.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-04/clinicalimpression-summary-endocrinologist.json) | ClinicalImpression | Report to the endocrinologist |
| [`flag-perio-glycemic-risk.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-04/flag-perio-glycemic-risk.json) | Flag | Periodontitis may worsen glycemic control |
| [`careplan-perio.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-04/careplan-perio.json) | CarePlan | Home care, planned treatment, recall, coordination |
| [`task-summary-delivery-pediatrician.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-04/task-summary-delivery-pediatrician.json) | Task | Tracks delivery to Dr. Smith |
| [`task-summary-delivery-endocrinologist.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-04/task-summary-delivery-endocrinologist.json) | Task | Tracks delivery to the endocrinologist |
| [`provenance-summary-pediatrician.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-04/provenance-summary-pediatrician.json) | Provenance | Author and transmitter, first report |
| [`provenance-summary-endocrinologist.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-04/provenance-summary-endocrinologist.json) | Provenance | Author and transmitter, second report |
| [`auditevent-summary-pediatrician.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-04/auditevent-summary-pediatrician.json) | AuditEvent | Routing by Connie, first report |
| [`auditevent-summary-endocrinologist.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-04/auditevent-summary-endocrinologist.json) | AuditEvent | Routing by Connie, second report |
| [`task-referral-tracking-completed.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-04/task-referral-tracking-completed.json) | Task | Referral `Task`, version 4: `completed` |
| [`servicerequest-referral-completed.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-04/servicerequest-referral-completed.json) | ServiceRequest | Referral as closed by the pediatric practice. In the Interaction 5 bundle |

---

## 11. Interaction 5: Claim Data

[Interaction summary](../use-cases/UC03-pediatric-referral/interactions/uc03-i5-billing-timothys-visit.md) · 2026-08-14

### Part A — Continuing from Interaction 4

1. Build the claim data from the three procedures.
2. Make it available to Gainwell.

### Part B — Starting here

Load [`interaction-04-bundle.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-04/interaction-04-bundle.json).

### Expected results

- [ ] Three lines: `D0150`, `D0272`, `D1330`.
- [ ] No line for `D4341`, no authorization number and no diagnosis code.
- [ ] The insurer is Gainwell. Dr. Watson is the rendering provider and Dr. Smith the referring provider.

### Notes

- The `ExplanationOfBenefit` is `draft` and `queued`: data for a claim, not a payer's decision. It has no profile.

### Resource Index — [`interaction-05/`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-05/)

| File | Type | Purpose |
|---|---|---|
| [`eob-timothy-dental-claims-sharing.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-05/eob-timothy-dental-claims-sharing.json) | ExplanationOfBenefit | Claim data: `D0150`, `D0272`, `D1330` |

---

## 12. Resource Index

Load order: durable and base in one transaction, then interactions in sequence. Or load one bundle, which includes everything up to that interaction. The plan's questionnaire, rule and library are in the bundles from Interaction 3 on.

| Bundle | Resources | New |
|---|---:|---:|
| [`interaction-01-bundle.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-01/interaction-01-bundle.json) | 44 | — |
| [`interaction-02-bundle.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-02/interaction-02-bundle.json) | 48 | 4 |
| [`interaction-03-bundle.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-03/interaction-03-bundle.json) | 70 | 22 |
| [`interaction-04-bundle.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-04/interaction-04-bundle.json) | 80 | 10 |
| [`interaction-05-bundle.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-05/interaction-05-bundle.json) | 81 | 1 |

All entries use `PUT`. Load one use case per server or partition; some use cases share resource ids.

### Durable — [`../fhir-resources/durable/`](../fhir-resources/durable/)

| File | Type | Purpose |
|---|---|---|
| [`org-nemg.json`](../fhir-resources/durable/organizations/org-nemg.json) | Organization | Northeast Medical Group – Pediatrics |
| [`org-cornell-scott.json`](../fhir-resources/durable/organizations/org-cornell-scott.json) | Organization | Cornell Scott-Hill Health Center |
| [`org-connie.json`](../fhir-resources/durable/organizations/org-connie.json) | Organization | Connie, the state HIE |
| [`org-benecare.json`](../fhir-resources/durable/organizations/org-benecare.json) | Organization | BeneCare |
| [`org-ctdhp.json`](../fhir-resources/durable/organizations/org-ctdhp.json) | Organization | Connecticut Dental Health Partnership |
| [`org-gainwell.json`](../fhir-resources/durable/organizations/org-gainwell.json) | Organization | Gainwell Technologies, the payer on the coverage |
| [`org-yale-diabetes.json`](../fhir-resources/durable/organizations/org-yale-diabetes.json) | Organization | Yale Children's Diabetes Program |
| [`pract-smith.json`](../fhir-resources/durable/practitioners/pract-smith.json) | Practitioner | Dr. Smith, pediatrician |
| [`pract-watson.json`](../fhir-resources/durable/practitioners/pract-watson.json) | Practitioner | Dr. Watson, pediatric dentist |
| [`pract-endo.json`](../fhir-resources/durable/practitioners/pract-endo.json) | Practitioner | Pediatric endocrinologist, not named |
| [`pract-dietitian.json`](../fhir-resources/durable/practitioners/pract-dietitian.json) | Practitioner | Registered dietitian, not named |
| [`loc-nemg.json`](../fhir-resources/durable/locations/loc-nemg.json) | Location | Northeast Medical Group |
| [`loc-cornell-scott.json`](../fhir-resources/durable/locations/loc-cornell-scott.json) | Location | Cornell Scott-Hill, dental |
| [`endpoint-nemg.json`](../fhir-resources/durable/endpoints/endpoint-nemg.json) | Endpoint | Northeast Medical Group endpoint |
| [`endpoint-cornell-scott.json`](../fhir-resources/durable/endpoints/endpoint-cornell-scott.json) | Endpoint | Cornell Scott-Hill endpoint |
| [`endpoint-connie.json`](../fhir-resources/durable/endpoints/endpoint-connie.json) | Endpoint | Connie endpoint |
| [`endpoint-benecare.json`](../fhir-resources/durable/endpoints/endpoint-benecare.json) | Endpoint | BeneCare endpoint |
| [`hs-cornell-scott-pediatric-dental.json`](../fhir-resources/durable/healthcare-services/hs-cornell-scott-pediatric-dental.json) | HealthcareService | Directory entry that BeneCare returns |
| [`insplan-ctdhp-huskyb.json`](../fhir-resources/durable/insurance-plans/insplan-ctdhp-huskyb.json) | InsurancePlan | HUSKY B dental benefit |
| [`plandef-ctdhp-d4341-pa-rule.json`](../fhir-resources/durable/payer-rules/plan-definitions/plandef-ctdhp-d4341-pa-rule.json) | PlanDefinition | Prior authorization rule for `D4341` |
| [`lib-ctdhp-d4341-pa-logic.json`](../fhir-resources/durable/payer-rules/libraries/lib-ctdhp-d4341-pa-logic.json) | Library | Placeholder. No executable logic |
| [`questionnaire-ctdhp-d4341-pa-dtr.json`](../fhir-resources/durable/payer-rules/questionnaires/questionnaire-ctdhp-d4341-pa-dtr.json) | Questionnaire | Questionnaire, six items |
| [`cds-hooks-discovery-ctdhp.json`](../fhir-resources/durable/cds-hooks/cds-hooks-discovery-ctdhp.json) | CDS Hooks service description | `order-sign` service description |

### Base — [`base/`](../fhir-resources/purpose-built/uc03-pediatric-referral/base/)

| File | Type | Purpose |
|---|---|---|
| [`patient-timothy-jones.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/base/patients/patient-timothy-jones.json) | Patient | Timothy Jones |
| [`relatedperson-timothy-guardian.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/base/related-persons/relatedperson-timothy-guardian.json) | RelatedPerson | Parent; receives the notifications |
| [`relatedperson-timothy-grandparent.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/base/related-persons/relatedperson-timothy-grandparent.json) | RelatedPerson | Grandparent; brings him to the visit |
| [`coverage-timothy-jones-huskyb.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/base/coverage/coverage-timothy-jones-huskyb.json) | Coverage | HUSKY B dental |
| [`consent-timothy-connie-hie.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/base/consent/consent-timothy-connie-hie.json) | Consent | Consent to exchange data through Connie |
| [`subscription-timothy-referral-status.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/base/subscriptions/subscription-timothy-referral-status.json) | Subscription | Notifications for the family's app |
| [`condition-e10-9-diabetes.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/base/conditions/condition-e10-9-diabetes.json) | Condition | Type 1 diabetes, `E10.9` |
| [`medicationrequest-insulin-lispro.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/base/medications/medicationrequest-insulin-lispro.json) | MedicationRequest | Insulin lispro, from the family's app |
| [`device-cgm.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/base/devices/device-cgm.json) | Device | Continuous glucose monitor |
| [`device-insulin-pump.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/base/devices/device-insulin-pump.json) | Device | Insulin pump |
| [`careteam-timothy.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/base/care-team/careteam-timothy.json) | CareTeam | Pediatrician, endocrinologist, dietitian |
| [`role-smith.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/base/practitioner-roles/role-smith.json) | PractitionerRole | Dr. Smith at Northeast Medical Group |
| [`role-watson.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/base/practitioner-roles/role-watson.json) | PractitionerRole | Dr. Watson at Cornell Scott-Hill |
| [`role-endo.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/base/practitioner-roles/role-endo.json) | PractitionerRole | Endocrinologist at Yale |

---

## 13. Clinical Review

A dentist has accepted the dental content. The medical content needs review by a pediatrician. Questions are listed under [Open Items](../use-cases/UC03-pediatric-referral/UC03-Pediatric-Referral.md#7-open-items) in the use case.
