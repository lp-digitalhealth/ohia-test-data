# UC05 Companion Guide — Oral Appliance Therapy for Obstructive Sleep Apnea

**Status:** Interactions 1–4 built in FHIR R4. No HL7 v2 or IHE 360X messages.

| Role | Organization |
|---|---|
| Patient | Maya Torres, 44, Jacksonville, FL |
| Referring | Dr. Priya Nanduri, River City Sleep Medicine |
| Receiving | Dr. Daniel Mercer, First Coast Dental Sleep Center |
| Payer | Florida Blue HMO (synthetic coverage rules and decisions) |
| Lab | SunCoast Oral Appliance Lab |

See also: [use case](../use-cases/UC05-Sleep-apnea/UC05-Medical-to-Dental-Sleep-Apnea.md), [interactions](../use-cases/UC05-Sleep-apnea/interactions/README.md), [readiness checklist](UC05-readiness-checklist.md), [stakeholder matrix](stakeholder-matrix.md).

---

## 0. Business Overview

- **I1:** Maya has moderate OSA and PAP intolerance. Her sleep physician orders an oral appliance and refers her to a dental sleep provider.
- **I2:** The dentist confirms candidacy and obtains prior authorization under the medical DME benefit.
- **I3:** The lab fabricates the appliance. The dentist delivers and titrates it, and prepares the claims-sharing package.
- **I4:** The dentist sends a treatment update. A repeat HSAT shows improvement, and the sleep physician closes the referral.

---

## 1. Testing One Part

| To test | Go to | Load first |
|---|---|---|
| CRD at order signing | [Interaction 1](#7-interaction-1-oral-appliance-order-and-dental-referral) | `durable/`, `base/` |
| Medical-to-dental referral | [Interaction 1](#7-interaction-1-oral-appliance-order-and-dental-referral) | `durable/`, `base/` |
| Dental findings | [Interaction 2](#8-interaction-2-dental-assessment-and-prior-authorization) | [`interaction-01-bundle.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-01/interaction-01-bundle.json) |
| DTR and PAS | [Interaction 2](#8-interaction-2-dental-assessment-and-prior-authorization) | [`interaction-01-bundle.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-01/interaction-01-bundle.json) |
| Lab order and device | [Interaction 3](#9-interaction-3-appliance-delivery-titration-and-billing) | [`interaction-02-bundle.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-02/interaction-02-bundle.json) |
| Claims sharing | [Interaction 3](#9-interaction-3-appliance-delivery-titration-and-billing) | [`interaction-02-bundle.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-02/interaction-02-bundle.json) |
| Referral closure | [Interaction 4](#10-interaction-4-follow-up-sleep-study-and-referral-closure) | [`interaction-03-bundle.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-03/interaction-03-bundle.json) |
| Patient notifications | [Patient-facing app](#6-patient-facing-app) | [`interaction-01-bundle.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-01/interaction-01-bundle.json) |

Each bundle includes all earlier interactions. To test an interaction, load the bundle before it, create the new resources, and compare with the bundle for that interaction.

---

## 2. Implementation Guides by Interaction

| Interaction | Standards |
|---|---|
| **I1** | Da Vinci CRD; ODE; HL7 Clinical Order Workflows (COW); US Core; Subscriptions Backport; SMART App Launch |
| **I2** | Da Vinci DTR, PAS; SMART App Launch; ODE; COW; US Core; Subscriptions Backport |
| **I3** | US Core; OHIA claims-sharing package (derived from CARIN Blue Button, no profile declared) |
| **I4** | ODE; COW; US Core; Subscriptions Backport |

Out of scope: X12 278, 837P, 835; provider directory search; HL7 v2; IHE 360X (not decided).

---

## 3. Referral Workflow (COW)

The `ServiceRequest` is the referral and is updated only by the sleep practice. The `Task` tracks the dental work and is updated by the dental practice.

| Date | `Task` | `ServiceRequest` | File |
|---|---|---|---|
| 03-13 | `requested`, `referral-sent` | `active` | [`task-uc05-dental-referral.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-01/task-uc05-dental-referral.json) |
| 03-16 | `accepted`, owner Dr. Mercer | `active` | [`task-uc05-dental-referral-accepted.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-02/task-uc05-dental-referral-accepted.json) |
| 03-20 | `in-progress`, `pa-approved` | `active` | [`task-uc05-dental-referral-pa-approved.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-02/task-uc05-dental-referral-pa-approved.json) |
| 05-18 | `completed`, `outcome-final` | `active` | [`task-uc05-dental-referral-completed.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-04/task-uc05-dental-referral-completed.json) |
| 05-25 | `completed` | `completed` | [`servicerequest-sleep-to-dental-referral-completed.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-04/servicerequest-sleep-to-dental-referral-completed.json) |

- The four `Task` files are versions of one resource, `Task/task-uc05-dental-referral`. Load in order with `PUT`.
- `Task.output` contains only what the dental practice returns. The repeat HSAT is not included.
- Bundles contain the latest `Task` version for that interaction. The `accepted` version and the completed `ServiceRequest` are not in a bundle; load them separately.
- The lab order has its own `Task` ([`task-lab-fabrication.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-03/task-lab-fabrication.json)) and identifier, `LAB-2026-UC05-001`.
- COW version: 1.0.0-ballot.

---

## 4. Setup by Role

### 4a. Sleep practice / EHR (I1, I4)

1. Load [`patient-maya-torres.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/base/patients/patient-maya-torres.json) and [`coverage-maya-torres-myblue-hmo.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/base/coverage/coverage-maya-torres-myblue-hmo.json).
2. **I1:** Sign [`servicerequest-oral-appliance-order.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-01/servicerequest-oral-appliance-order.json). Call the payer's `order-sign` service and display the response.
3. **I1:** Send [`servicerequest-sleep-to-dental-referral.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-01/servicerequest-sleep-to-dental-referral.json) and [`task-uc05-dental-referral.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-01/task-uc05-dental-referral.json) with the referenced resources.
4. **I4:** Receive the treatment update. Record the repeat HSAT and the clinical impression. Set the referral to `completed`.

### 4b. Dental practice / PMS (I1–I4)

1. **I1:** Receive the referral and `Task`. Store the referral identifier, `REF-2026-UC05-001`.
2. **I2:** Set the `Task` to `accepted` with an owner. Record the exam (`Procedure`), findings and readiness assessment. Complete the payer form. Submit the prior authorization and store the authorization number.
3. **I3:** Send the lab order after approval. Record the device, delivery and titrations. Create the claims-sharing package.
4. **I4:** Send the treatment update. Set the `Task` to `completed`.

Dental findings carry no diagnosis code. `G47.33` on the prior authorization and claim comes from the referral.

### 4c. Payer (I1–I3)

1. Load [`insplan-florida-blue-myblue-hmo-2026.json`](../fhir-resources/durable/insurance-plans/insplan-florida-blue-myblue-hmo-2026.json), [`plandef-florida-blue-e0486-pa-rule.json`](../fhir-resources/durable/payer-rules/plan-definitions/plandef-florida-blue-e0486-pa-rule.json), [`lib-florida-blue-e0486-pa-logic.json`](../fhir-resources/durable/payer-rules/libraries/lib-florida-blue-e0486-pa-logic.json) and [`questionnaire-florida-blue-e0486-pa-dtr.json`](../fhir-resources/durable/payer-rules/questionnaires/questionnaire-florida-blue-e0486-pa-dtr.json).
2. **I1:** Expose the `order-sign` service in [`cds-hooks-discovery-florida-blue-e0486.json`](../fhir-resources/durable/cds-hooks/cds-hooks-discovery-florida-blue-e0486.json). For `E0486`, return prior authorization required, with the documentation list. No sample card is provided.
3. **I2:** Accept [`claim-e0486-priorauth.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-02/claim-e0486-priorauth.json). Return [`claimresponse-e0486-priorauth-approved.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-02/claimresponse-e0486-priorauth-approved.json).
4. **I3 (optional):** Adjudicate the medical claim. See [`claimresponse-e0486-medical-adjudicated.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-03/claimresponse-e0486-medical-adjudicated.json) and [`eob-e0486-medical.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-03/eob-e0486-medical.json).

The rule library is not executable. A fixed response is sufficient.

### 4d. Lab (I3)

Receive [`servicerequest-lab-fabrication.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-03/servicerequest-lab-fabrication.json) and [`task-lab-fabrication.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-03/task-lab-fabrication.json). Return the device.

### 4e. Patient app

See [section 6](#6-patient-facing-app).

---

## 5. Stubs

| Missing partner | Minimum |
|---|---|
| Sleep practice | Sends the I1 referral and `Task`; receives the I4 update |
| Dental practice | Updates the `Task` through its four versions; returns the readiness assessment and treatment update |
| Payer | Fixed CRD response, payer form, fixed approval with authorization number |
| Lab | Receives the order; returns a device with lot and serial number |
| Patient app | Displays the four notifications |

---

## 6. Patient-Facing App

1. Create both subscriptions: [`subscription-maya-uc05-milestones.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/base/subscriptions/subscription-maya-uc05-milestones.json) (referral `Task`, dental practice) and [`subscription-maya-uc05-referral-closed.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/base/subscriptions/subscription-maya-uc05-referral-closed.json) (referral `ServiceRequest`, sleep practice).
2. Display a notification at each status below.
3. Retrieve records through SMART App Launch.

| Date | Notification | Trigger |
|---|---|---|
| 03-13 | "Referral sent to First Coast Dental Sleep Center." | `Task` `referral-sent` |
| 03-20 | "Oral appliance approved — ready for fabrication." | `Task` `pa-approved`. Text in [`communicationrequest-patient-pa-approved.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-02/communicationrequest-patient-pa-approved.json) |
| 05-18 | "Your dental treatment is complete. Your sleep doctor will check the results." | `Task` `outcome-final` |
| 05-25 | "Your oral appliance referral is complete." | `ServiceRequest` `completed` |

- No notification for referral acceptance, the dental assessment, prior authorization submission, the lab order or provider-to-provider messages.
- The second subscription fires on any change to the referral. Display a notification only when the status is `completed`.
- The paid claim ([`eob-e0486-medical.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-03/eob-e0486-medical.json)) is available through the payer's Patient Access API after 04-21.

---

## 7. Interaction 1: Oral Appliance Order and Dental Referral

[Interaction summary](../use-cases/UC05-Sleep-apnea/interactions/uc05-i1-oral-appliance-order-and-referral.md) · 2026-03-13

### Part A — Full sequence

1. Load durable and base files ([section 11](#11-resource-index)).
2. Load the HSAT, PAP and OSA resources.
3. Sign the appliance order and receive the CRD response.
4. Send the referral, `Task` and `Provenance`.

### Part B — Starting here

Receiving system only: load [`interaction-01-bundle.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-01/interaction-01-bundle.json).

### Expected results

- [ ] The CRD response is displayed at order signing and lists the dental candidacy assessment.
- [ ] The dental practice receives the referral with REI 22.6, PAP history and coverage.
- [ ] The appliance order and referral are stored as separate `ServiceRequest`s.

### Resource Index — [`interaction-01/`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-01/)

| File | Type | Purpose |
|---|---|---|
| [`servicerequest-sleep-to-dental-referral.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-01/servicerequest-sleep-to-dental-referral.json) | ServiceRequest | Referral |
| [`task-uc05-dental-referral.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-01/task-uc05-dental-referral.json) | Task | Referral `Task`: `requested`, `referral-sent` |
| [`servicerequest-oral-appliance-order.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-01/servicerequest-oral-appliance-order.json) | ServiceRequest | Appliance order, `E0486` |
| [`provenance-sleep-to-dental-referral.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-01/provenance-sleep-to-dental-referral.json) | Provenance | Referral authorship |
| [`encounter-sleep-followup-oat-decision.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-01/encounter-sleep-followup-oat-decision.json) | Encounter | Sleep follow-up visit, March 13 |
| [`condition-maya-osa.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-01/condition-maya-osa.json) | Condition | OSA, `G47.33`, moderate |
| [`servicerequest-initial-hsat.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-01/servicerequest-initial-hsat.json) | ServiceRequest | Initial HSAT order |
| [`procedure-initial-hsat.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-01/procedure-initial-hsat.json) | Procedure | Initial HSAT |
| [`diagnosticreport-initial-hsat.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-01/diagnosticreport-initial-hsat.json) | DiagnosticReport | Initial HSAT report |
| [`observation-initial-rei.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-01/observation-initial-rei.json) | Observation | REI 22.6 events/hour |
| [`observation-initial-oxygen-nadir.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-01/observation-initial-oxygen-nadir.json) | Observation | Oxygen nadir 83% |
| [`observation-epworth-initial.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-01/observation-epworth-initial.json) | Observation | Epworth score 15 |
| [`documentreference-initial-hsat-report.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-01/documentreference-initial-hsat-report.json) | DocumentReference | HSAT report (link) |
| [`devicerequest-apap-trial.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-01/devicerequest-apap-trial.json) | DeviceRequest | APAP trial, 21 nights |
| [`observation-pap-nights-monitored.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-01/observation-pap-nights-monitored.json) | Observation | 21 nights monitored |
| [`observation-pap-nights-used.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-01/observation-pap-nights-used.json) | Observation | Used on 9 nights |
| [`observation-pap-nights-over-four-hours.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-01/observation-pap-nights-over-four-hours.json) | Observation | Over four hours on 3 nights |
| [`observation-pap-intolerance.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-01/observation-pap-intolerance.json) | Observation | PAP intolerance: claustrophobia, air leak, facial irritation |
| [`documentreference-pap-adherence.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-01/documentreference-pap-adherence.json) | DocumentReference | PAP adherence report (link) |

---

## 8. Interaction 2: Dental Assessment and Prior Authorization

[Interaction summary](../use-cases/UC05-Sleep-apnea/interactions/uc05-i2-dental-assessment-and-prior-authorization.md) · 2026-03-16 to 03-20

### Part A — Continuing from Interaction 1

1. Accept the referral.
2. Record the encounter, the exam (`Procedure`), findings, radiograph and scans.
3. Issue the readiness assessment.
4. Complete the payer form (18 questions).
5. Submit the prior authorization and receive the approval.
6. Update the `Task` with the assessment and approval as outputs.

### Part B — Starting here

Load [`interaction-01-bundle.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-01/interaction-01-bundle.json). Payer only: also load [`claim-e0486-priorauth.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-02/claim-e0486-priorauth.json) and its referenced resources from [`interaction-02-bundle.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-02/interaction-02-bundle.json).

### Expected results

- [ ] The sleep practice sees the acceptance and the owner.
- [ ] The request references evidence from both practices, and all references resolve.
- [ ] The payer distinguishes the ordering physician from the rendering dentist.
- [ ] The authorization number, `AUTH-UC05-E0486-260320`, is stored.

### Notes

- Form questions 9–11 are worded as negatives ("No active periodontal infection" = `true`). The matching `Observation`s are worded as positives (`false`). Do not copy the values directly.
- Zero amounts in the request and approval are placeholders.

### Resource Index — [`interaction-02/`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-02/)

| File | Type | Purpose |
|---|---|---|
| [`task-uc05-dental-referral-accepted.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-02/task-uc05-dental-referral-accepted.json) | Task | Referral `Task`, version 2: `accepted`, March 16. Not in a bundle |
| [`encounter-dental-oat-readiness.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-02/encounter-dental-oat-readiness.json) | Encounter | Candidacy evaluation, March 18 |
| [`procedure-maya-comprehensive-evaluation.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-02/procedure-maya-comprehensive-evaluation.json) | Procedure | The exam, `D0150` |
| [`diagnosticreport-oat-readiness.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-02/diagnosticreport-oat-readiness.json) | DiagnosticReport | Readiness assessment |
| [`observation-no-active-periodontal-infection.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-02/observation-no-active-periodontal-infection.json) | Observation | Active periodontal infection: `false` |
| [`observation-no-unstable-dentition.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-02/observation-no-unstable-dentition.json) | Observation | Unstable dentition: `false` |
| [`observation-no-tmj-contraindication.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-02/observation-no-tmj-contraindication.json) | Observation | TMJ contraindication: `false` |
| [`observation-adequate-protrusive-range.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-02/observation-adequate-protrusive-range.json) | Observation | Protrusive range adequate: `true` |
| [`observation-adequate-appliance-retention.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-02/observation-adequate-appliance-retention.json) | Observation | Appliance retention adequate: `true` |
| [`observation-periodontal-status.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-02/observation-periodontal-status.json) | Observation | Periodontal status: stable |
| [`observation-missing-teeth-assessment.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-02/observation-missing-teeth-assessment.json) | Observation | Missing teeth: retention not compromised |
| [`observation-mandibular-range-of-motion.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-02/observation-mandibular-range-of-motion.json) | Observation | Range of motion: adequate for titration |
| [`imagingstudy-panoramic.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-02/imagingstudy-panoramic.json) | ImagingStudy | Panoramic radiograph (`D0330`), metadata and link |
| [`documentreference-panoramic-report.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-02/documentreference-panoramic-report.json) | DocumentReference | Panoramic report (link) |
| [`documentreference-digital-intraoral-scans.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-02/documentreference-digital-intraoral-scans.json) | DocumentReference | Intraoral scans (three links) |
| [`questionnaireresponse-e0486-pa-dtr.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-02/questionnaireresponse-e0486-pa-dtr.json) | QuestionnaireResponse | Completed payer form |
| [`claim-e0486-priorauth.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-02/claim-e0486-priorauth.json) | Claim | Prior authorization request |
| [`claimresponse-e0486-priorauth-approved.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-02/claimresponse-e0486-priorauth-approved.json) | ClaimResponse | Prior authorization approval |
| [`provenance-dental-pa-submission.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-02/provenance-dental-pa-submission.json) | Provenance | Prior authorization authorship |
| [`task-uc05-dental-referral-pa-approved.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-02/task-uc05-dental-referral-pa-approved.json) | Task | Referral `Task`, version 3: `in-progress`, `pa-approved` |
| [`communicationrequest-patient-pa-approved.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-02/communicationrequest-patient-pa-approved.json) | CommunicationRequest | Patient notification text |

---

## 9. Interaction 3: Appliance Delivery, Titration and Billing

[Interaction summary](../use-cases/UC05-Sleep-apnea/interactions/uc05-i3-appliance-delivery-titration-and-billing.md) · 2026-03-23 to 05-18

### Part A — Continuing from Interaction 2

1. Send the lab order with the approval and scans.
2. Record the device, delivery and placement (`D9947`).
3. Create the claims-sharing package.
4. Record three titrations (`D9948`).
5. Optional: submit and adjudicate the medical claim.

### Part B — Starting here

Load [`interaction-02-bundle.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-02/interaction-02-bundle.json). Compare the claims-sharing package with [`eob-e0486-claims-sharing.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-03/eob-e0486-claims-sharing.json).

### Expected results

- [ ] The lab order is dated after the approval and references it.
- [ ] The device is retrievable by serial number, `UC05-MAD-000184`.
- [ ] The claims-sharing package has one line with `E0486` and `D9947`, no amounts, and the authorization number.
- [ ] The medical claim has one line, `E0486`.

### Notes

- [`eob-e0486-claims-sharing.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-03/eob-e0486-claims-sharing.json) is the claims-sharing package (`queued`). [`eob-e0486-medical.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-03/eob-e0486-medical.json) is the payer's adjudicated EOB (`complete`).

### Resource Index — [`interaction-03/`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-03/)

| File | Type | Purpose |
|---|---|---|
| [`servicerequest-lab-fabrication.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-03/servicerequest-lab-fabrication.json) | ServiceRequest | Lab order |
| [`task-lab-fabrication.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-03/task-lab-fabrication.json) | Task | Lab `Task`, completed April 1 |
| [`device-maya-mandibular-advancement.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-03/device-maya-mandibular-advancement.json) | Device | Appliance, lot and serial number |
| [`encounter-appliance-delivery.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-03/encounter-appliance-delivery.json) | Encounter | Delivery visit, April 6 |
| [`procedure-appliance-placement.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-03/procedure-appliance-placement.json) | Procedure | Appliance placement, `D9947` |
| [`supplydelivery-appliance.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-03/supplydelivery-appliance.json) | SupplyDelivery | Appliance delivery |
| [`encounter-titration-1.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-03/encounter-titration-1.json) | Encounter | Titration visit, April 20 |
| [`procedure-titration-1.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-03/procedure-titration-1.json) | Procedure | `D9948`, 4.0 mm |
| [`encounter-titration-2.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-03/encounter-titration-2.json) | Encounter | Titration visit, May 4 |
| [`procedure-titration-2.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-03/procedure-titration-2.json) | Procedure | `D9948`, 5.5 mm |
| [`encounter-titration-3.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-03/encounter-titration-3.json) | Encounter | Titration visit, May 18 |
| [`procedure-titration-3.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-03/procedure-titration-3.json) | Procedure | `D9948`, 6.5 mm |
| [`eob-e0486-claims-sharing.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-03/eob-e0486-claims-sharing.json) | ExplanationOfBenefit | Claims-sharing package |
| [`provenance-e0486-medical-claim.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-03/provenance-e0486-medical-claim.json) | Provenance | Claim authorship and sources |
| [`claim-e0486-medical.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-03/claim-e0486-medical.json) | Claim | Medical claim (optional) |
| [`claimresponse-e0486-medical-adjudicated.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-03/claimresponse-e0486-medical-adjudicated.json) | ClaimResponse | Adjudication and payment (optional) |
| [`eob-e0486-medical.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-03/eob-e0486-medical.json) | ExplanationOfBenefit | Adjudicated EOB (optional) |

---

## 10. Interaction 4: Follow-up Sleep Study and Referral Closure

[Interaction summary](../use-cases/UC05-Sleep-apnea/interactions/uc05-i4-follow-up-sleep-study-and-referral-closure.md) · 2026-05-18 to 05-25

### Part A — Continuing from Interaction 3

1. Send the treatment update and complete the `Task`.
2. Order and record the repeat HSAT.
3. Record the clinical impression.
4. Complete the referral.

### Part B — Starting here

Load [`interaction-03-bundle.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-03/interaction-03-bundle.json). Referral closure only: the referral, an `in-progress` `Task`, the initial HSAT and the device are sufficient.

### Expected results

- [ ] On May 18 the `Task` is `completed` and the referral is `active`.
- [ ] The sleep practice can compare REI 22.6 and 7.8, and oxygen nadir 83% and 90%.
- [ ] On May 25 the sleep practice sets the referral to `completed`.

### Resource Index — [`interaction-04/`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-04/)

| File | Type | Purpose |
|---|---|---|
| [`communication-dental-to-sleep-update.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-04/communication-dental-to-sleep-update.json) | Communication | Treatment update message |
| [`diagnosticreport-dental-treatment-update.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-04/diagnosticreport-dental-treatment-update.json) | DiagnosticReport | Treatment update |
| [`observation-patient-reported-sleep-improved.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-04/observation-patient-reported-sleep-improved.json) | Observation | Patient-reported sleep, improved |
| [`observation-daytime-sleepiness-improved.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-04/observation-daytime-sleepiness-improved.json) | Observation | Daytime sleepiness, improved |
| [`observation-final-protrusive-setting.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-04/observation-final-protrusive-setting.json) | Observation | Final protrusive setting, 6.5 mm |
| [`servicerequest-followup-hsat.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-04/servicerequest-followup-hsat.json) | ServiceRequest | Repeat HSAT order |
| [`procedure-followup-hsat.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-04/procedure-followup-hsat.json) | Procedure | Repeat HSAT, appliance in place |
| [`diagnosticreport-followup-hsat.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-04/diagnosticreport-followup-hsat.json) | DiagnosticReport | Repeat HSAT report |
| [`observation-followup-rei.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-04/observation-followup-rei.json) | Observation | REI 7.8 events/hour |
| [`observation-followup-oxygen-nadir.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-04/observation-followup-oxygen-nadir.json) | Observation | Oxygen nadir 90% |
| [`clinicalimpression-oat-effectiveness.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-04/clinicalimpression-oat-effectiveness.json) | ClinicalImpression | Treatment effectiveness |
| [`task-uc05-dental-referral-completed.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-04/task-uc05-dental-referral-completed.json) | Task | Referral `Task`, version 4: `completed`, `outcome-final`, May 18 |
| [`servicerequest-sleep-to-dental-referral-completed.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-04/servicerequest-sleep-to-dental-referral-completed.json) | ServiceRequest | Referral `completed`, May 25. Not in a bundle |
| [`provenance-referral-loop-closure.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-04/provenance-referral-loop-closure.json) | Provenance | Outcome and closure authorship |

---

## 11. Resource Index

Load order: durable, base, then interactions in sequence. Or load one bundle, which includes everything up to that interaction.

| Bundle | Resources | New |
|---|---:|---:|
| [`interaction-01-bundle.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-01/interaction-01-bundle.json) | 58 | — |
| [`interaction-02-bundle.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-02/interaction-02-bundle.json) | 77 | 19 |
| [`interaction-03-bundle.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-03/interaction-03-bundle.json) | 94 | 17 |
| [`interaction-04-bundle.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-04/interaction-04-bundle.json) | 106 | 12 |

All entries use `PUT`. Load one use case per server or partition; some use cases share resource ids.

### Durable — [`../fhir-resources/durable/`](../fhir-resources/durable/)

| File | Type | Purpose |
|---|---|---|
| [`org-river-city-sleep-medicine.json`](../fhir-resources/durable/organizations/org-river-city-sleep-medicine.json) | Organization | Sleep practice |
| [`org-first-coast-dental-sleep.json`](../fhir-resources/durable/organizations/org-first-coast-dental-sleep.json) | Organization | Dental practice |
| [`org-florida-blue-hmo.json`](../fhir-resources/durable/organizations/org-florida-blue-hmo.json) | Organization | Test payer |
| [`org-suncoast-oral-appliance-lab.json`](../fhir-resources/durable/organizations/org-suncoast-oral-appliance-lab.json) | Organization | Dental lab |
| [`pract-priya-nanduri.json`](../fhir-resources/durable/practitioners/pract-priya-nanduri.json) | Practitioner | Dr. Nanduri, sleep physician |
| [`pract-daniel-mercer.json`](../fhir-resources/durable/practitioners/pract-daniel-mercer.json) | Practitioner | Dr. Mercer, dentist |
| [`loc-river-city-sleep-medicine.json`](../fhir-resources/durable/locations/loc-river-city-sleep-medicine.json) | Location | Sleep practice location |
| [`loc-first-coast-dental-sleep.json`](../fhir-resources/durable/locations/loc-first-coast-dental-sleep.json) | Location | Dental practice location |
| [`loc-suncoast-oral-appliance-lab.json`](../fhir-resources/durable/locations/loc-suncoast-oral-appliance-lab.json) | Location | Lab location (no street address) |
| [`endpoint-river-city-sleep-medicine.json`](../fhir-resources/durable/endpoints/endpoint-river-city-sleep-medicine.json) | Endpoint | Sleep practice FHIR endpoint (synthetic) |
| [`endpoint-first-coast-dental-sleep.json`](../fhir-resources/durable/endpoints/endpoint-first-coast-dental-sleep.json) | Endpoint | Dental practice FHIR endpoint (synthetic) |
| [`endpoint-florida-blue-hmo.json`](../fhir-resources/durable/endpoints/endpoint-florida-blue-hmo.json) | Endpoint | Payer FHIR endpoint (synthetic) |
| [`endpoint-suncoast-oral-appliance-lab.json`](../fhir-resources/durable/endpoints/endpoint-suncoast-oral-appliance-lab.json) | Endpoint | Lab endpoint (synthetic) |
| [`hs-river-city-sleep-medicine.json`](../fhir-resources/durable/healthcare-services/hs-river-city-sleep-medicine.json) | HealthcareService | Sleep medicine service, in network (assumed) |
| [`hs-first-coast-dental-sleep.json`](../fhir-resources/durable/healthcare-services/hs-first-coast-dental-sleep.json) | HealthcareService | Dental sleep service, in network (assumed) |
| [`insplan-florida-blue-myblue-hmo-2026.json`](../fhir-resources/durable/insurance-plans/insplan-florida-blue-myblue-hmo-2026.json) | InsurancePlan | Plan and `E0486` benefit |
| [`plandef-florida-blue-e0486-pa-rule.json`](../fhir-resources/durable/payer-rules/plan-definitions/plandef-florida-blue-e0486-pa-rule.json) | PlanDefinition | Prior authorization rule for `E0486` |
| [`lib-florida-blue-e0486-pa-logic.json`](../fhir-resources/durable/payer-rules/libraries/lib-florida-blue-e0486-pa-logic.json) | Library | Rule logic (description only) |
| [`questionnaire-florida-blue-e0486-pa-dtr.json`](../fhir-resources/durable/payer-rules/questionnaires/questionnaire-florida-blue-e0486-pa-dtr.json) | Questionnaire | Payer form, 18 questions |
| [`org-riverbend-family-health.json`](../fhir-resources/durable/endpoints/org-riverbend-family-health.json) | Organization | Primary care practice |
| [`loc-riverbend-family-health.json`](../fhir-resources/durable/endpoints/loc-riverbend-family-health.json) | Location | Primary care location |
| [`endpoint-riverbend-family-health.json`](../fhir-resources/durable/endpoints/endpoint-riverbend-family-health.json) | Endpoint | Primary care endpoint (synthetic) |
| [`pract-elena-ruiz.json`](../fhir-resources/durable/endpoints/pract-elena-ruiz.json) | Practitioner | Dr. Ruiz, primary care physician |
| [`cds-hooks-discovery-florida-blue-e0486.json`](../fhir-resources/durable/cds-hooks/cds-hooks-discovery-florida-blue-e0486.json) | CDS Hooks service description | `order-sign` service description |

The CDS Hooks file is not a FHIR resource and is not in a bundle.

### Base — [`../fhir-resources/purpose-built/uc05-sleep-apnea/base/`](../fhir-resources/purpose-built/uc05-sleep-apnea/base/)

| File | Type | Purpose |
|---|---|---|
| [`servicerequest-pcp-to-sleep-antecedent.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/base/antecedent-referral/servicerequest-pcp-to-sleep-antecedent.json) | ServiceRequest | PCP referral to sleep medicine (background) |
| [`careteam-maya-osa.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/base/care-team/careteam-maya-osa.json) | CareTeam | Primary care, sleep physician, dentist |
| [`condition-maya-hypertension.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/base/conditions/condition-maya-hypertension.json) | Condition | Hypertension |
| [`condition-maya-obesity.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/base/conditions/condition-maya-obesity.json) | Condition | Obesity |
| [`consent-maya-cross-provider-exchange.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/base/consent/consent-maya-cross-provider-exchange.json) | Consent | Consent for cross-provider exchange |
| [`coverage-maya-torres-myblue-hmo.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/base/coverage/coverage-maya-torres-myblue-hmo.json) | Coverage | Medical coverage |
| [`observation-maya-bmi.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/base/observations/observation-maya-bmi.json) | Observation | BMI 36 |
| [`observation-maya-snoring.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/base/observations/observation-maya-snoring.json) | Observation | Loud snoring |
| [`observation-maya-stop-bang-score.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/base/observations/observation-maya-stop-bang-score.json) | Observation | STOP-Bang score 5 |
| [`observation-maya-witnessed-apnea.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/base/observations/observation-maya-witnessed-apnea.json) | Observation | Witnessed apnea |
| [`patient-maya-torres.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/base/patients/patient-maya-torres.json) | Patient | Patient |
| [`role-daniel-mercer-dental-sleep.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/base/practitioner-roles/role-daniel-mercer-dental-sleep.json) | PractitionerRole | Dr. Mercer at First Coast |
| [`role-elena-ruiz-pcp.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/base/practitioner-roles/role-elena-ruiz-pcp.json) | PractitionerRole | Dr. Ruiz at Riverbend |
| [`role-priya-nanduri-sleep.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/base/practitioner-roles/role-priya-nanduri-sleep.json) | PractitionerRole | Dr. Nanduri at River City |
| [`subscription-maya-uc05-milestones.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/base/subscriptions/subscription-maya-uc05-milestones.json) | Subscription | Patient app subscription to the `Task` |
| [`subscription-maya-uc05-referral-closed.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/base/subscriptions/subscription-maya-uc05-referral-closed.json) | Subscription | Patient app subscription to the referral |

---

## 12. Tooling

- **FHIR R4 server.** Load files with `PUT [base]/{type}/{id}` and bundles with `POST [base]`.
- **CRD.** Any HTTP client can send the `order-sign` call.
- **Validation.** HL7 FHIR Validator, using each file's `meta.profile`. Allow example web addresses (`-allow-example-urls true`). All files pass.
- **Images and scans.** Links use `example.org` and do not resolve. Substitute your own image to test retrieval.
- **SMART registration.** Register with each server before the event. Do not commit client secrets.

---

## 13. Known Limitations

| Item | Detail |
|---|---|
| Referral is `active` in the I4 bundle | Load the completed referral separately |
| Lab `Task` | Declares no COW profile |
| Local codes (`https://uc05.ohia.example.org/…`) | No standard code verified |
| REI | Text only; LOINC 2.83 has no code |
| STOP-Bang score, witnessed apnea | Text only; no standard code verified. Score only: the questionnaire is copyrighted and is not included |
| Appointment | Not built |
| Titration encounters | Not linked to the referral |
| Some resources declare no profile | No matching profile verified |

Report anything else as an issue in this repository.
