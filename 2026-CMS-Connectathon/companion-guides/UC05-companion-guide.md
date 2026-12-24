# UC05 Companion Guide — Oral Appliance Therapy for Sleep Apnea (Medical-to-Dental, Medical Benefit)

**Status:** interactions 1–4 are built as FHIR resources. There is no HL7 v2 or IHE 360X message for this use case.

**Patient:** Maya Torres, 44, Jacksonville, FL. **Payer:** Florida Blue HMO (a real company; its rules, prices and decisions here are invented). **Referring:** Dr. Priya Nanduri, River City Sleep Medicine (fictional). **Receiving:** Dr. Daniel Mercer, First Coast Dental Sleep Center (fictional).

**How this guide relates to the other documents:** the [use case](../use-cases/UC05-Sleep-apnea/UC05-Medical-to-Dental-Sleep-Apnea.md) tells the story. The [interactions](../use-cases/UC05-Sleep-apnea/interactions/README.md) break it into four parts. This guide says what to load and what to do. The [readiness checklist](UC05-readiness-checklist.md) is for checking yourself. The [stakeholder matrix](stakeholder-matrix.md) shows which standards apply where.

This guide says what your system needs to be able to do. It does not say how to build it.

---

## 0. Business Overview (no technical background needed)

Maya has sleep apnea and cannot tolerate the breathing machine. Her sleep physician orders a custom oral appliance, which only a dentist can assess for and provide, and which her **medical** plan pays for after prior authorization.

- **I1:** the physician orders the appliance, learns what the plan requires, and refers Maya to the dentist.
- **I2:** the dentist finds her a suitable candidate and requests authorization with evidence from both offices. The plan approves.
- **I3:** a lab makes the appliance, the dentist delivers and adjusts it, and the practice prepares the bill.
- **I4:** the dentist reports back and completes the dental work. A second sleep test shows that it works, and the physician closes the referral.

---

## 1. Test Only the Part You Need

You do not have to run the whole story. Find your row, load the starting state, and go to that section.

| You want to test | Go to | Starting state to load first |
|---|---|---|
| Checking requirements while an order is signed (CRD) | [Interaction 1](#7-interaction-1-the-mask-didnt-work) | `durable/` and `base/` |
| Sending or receiving a medical-to-dental referral | [Interaction 1](#7-interaction-1-the-mask-didnt-work) | `durable/` and `base/` |
| The plan's form and prior authorization (DTR, PAS) | [Interaction 2](#8-interaction-2-two-offices-one-request) | [`interaction-01-bundle.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-01/interaction-01-bundle.json) |
| Dental findings as data | [Interaction 2](#8-interaction-2-two-offices-one-request) | [`interaction-01-bundle.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-01/interaction-01-bundle.json) |
| Lab order, device record | [Interaction 3](#9-interaction-3-one-device-two-codes) | [`interaction-02-bundle.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-02/interaction-02-bundle.json) |
| Dental work on a medical claim | [Interaction 3](#9-interaction-3-one-device-two-codes) | [`interaction-02-bundle.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-02/interaction-02-bundle.json) |
| Reporting back and closing a referral | [Interaction 4](#10-interaction-4-did-it-work) | [`interaction-03-bundle.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-03/interaction-03-bundle.json) |
| Patient notifications | [Patient-facing app](#6-patient-facing-app-all-interactions) | [`interaction-01-bundle.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-01/interaction-01-bundle.json), then the later `Task` files one by one, then the completed referral |

**Each bundle holds everything up to its own interaction.** To test interaction 3, load the interaction 2 bundle and create the interaction 3 content yourself. To see the expected result, compare with the interaction 3 bundle.

---

## 2. Which Standards Apply

| Interaction | Standards |
|---|---|
| **I1** | Da Vinci CRD; ODE referral and `Task`, built on HL7 Clinical Order Workflows (COW); US Core; Subscriptions Backport; SMART App Launch (patient app) |
| **I2** | Da Vinci DTR and PAS; SMART App Launch (opens the form); ODE and US Core; Subscriptions Backport |
| **I3** | US Core; the OHIA claims-sharing package (derived from CARIN Blue Button; declares no profile) |
| **I4** | ODE `Task` and COW; US Core; Subscriptions Backport |

**Not in scope:** X12 278 (replaced by PAS), the 837P and 835 files, a provider directory search, HL7 v2.

**Not decided:** whether the sleep practice would send I1 as IHE 360X through the bridge, as in UC01. Test with FHIR.

---

## 3. How the Referral Follows Clinical Order Workflows (COW)

COW is HL7's guide for orders and referrals. ODE builds its referral `Task` on it. The idea is simple: **the request says what is authorized, and the `Task` says how far the work is.** Each belongs to one side.

| Date | `Task`: the dental practice's work | `ServiceRequest`: the physician's referral | File |
|---|---|---|---|
| 03-13 | `requested`, `referral-sent`. No owner | `active` | [`task-uc05-dental-referral.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-01/task-uc05-dental-referral.json) |
| 03-16 | `accepted`. Dr. Mercer is the owner | `active` | [`task-uc05-dental-referral-accepted.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-02/task-uc05-dental-referral-accepted.json) |
| 03-20 | `in-progress`, `pa-approved` | `active` | [`task-uc05-dental-referral-pa-approved.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-02/task-uc05-dental-referral-pa-approved.json) |
| 05-18 | **`completed`**, `outcome-final`, with the update as a result | `active` | [`task-uc05-dental-referral-completed.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-04/task-uc05-dental-referral-completed.json) |
| 05-25 | no change | **`completed`** by the physician | [`servicerequest-sleep-to-dental-referral-completed.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-04/servicerequest-sleep-to-dental-referral-completed.json) |

**Rules to test**

- **One `Task`.** The four `Task` files are four versions of one resource, `Task/task-uc05-dental-referral`. Load them in order with `PUT`; do not create four.
- **The dental practice never changes the referral.** It reports on the `Task`.
- **`Task.output` holds what the dental practice returned.** The second sleep test and the conclusion are the physician's own work, so they are not in it.
- **A completed `Task` does not close the referral.** It tells the physician to decide. COW lets the referrer keep the request active, and here that lasts one week.
- **The lab order is a second order with its own `Task`** ([`task-lab-fabrication.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-03/task-lab-fabrication.json)). It has its own number, `LAB-2026-UC05-001`, and not the referral's.

**Which version is in a bundle?** Always the last one of that interaction. The interaction 2 bundle holds `pa-approved`, so to test acceptance load the `accepted` file by itself. No bundle holds the completed referral: load the interaction 4 bundle, then that file.

COW is still a ballot version (1.0.0-ballot), so its rules may change.

---

## 4. Preparation, by Role

### 4a. Sleep practice / EHR (I1, I4)

1. Load Maya and her coverage: [`patient-maya-torres.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/base/patients/patient-maya-torres.json), [`coverage-maya-torres-myblue-hmo.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/base/coverage/coverage-maya-torres-myblue-hmo.json).
2. When the order in [`servicerequest-oral-appliance-order.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-01/servicerequest-oral-appliance-order.json) is signed, call the plan's `order-sign` service and show the answer.
3. Send the referral ([`servicerequest-sleep-to-dental-referral.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-01/servicerequest-sleep-to-dental-referral.json)) and its `Task` ([`task-uc05-dental-referral.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-01/task-uc05-dental-referral.json)) together, with everything the referral points to.
4. **At I4:** accept the dentist's update, file the second sleep test, record the conclusion, and close the referral ([`servicerequest-sleep-to-dental-referral-completed.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-04/servicerequest-sleep-to-dental-referral-completed.json)).

### 4b. Dental practice / PMS (I1 to I4)

1. **At I1:** receive the referral and its `Task`. Keep the number `REF-2026-UC05-001`. **Never change the referral itself.**
2. **At I2:** accept: set the `Task` to `accepted`, with an owner. Then record each finding as its own `Observation`, then the readiness assessment. Fill in the plan's form with your answers and the physician's evidence. Submit the request. Keep the authorization number.
3. **At I3:** order from the lab only after approval. Record the device, the delivery and the adjustments. Build the claims-sharing package: one line, both codes, no amounts.
4. **At I4:** send the update when the last adjustment is done, and complete the `Task`. Do not state that the apnea is controlled.

**Two rules for dental records here:** no diagnosis codes in the dentist's own findings, and no diagnosis of sleep apnea at all. The `G47.33` on your requests comes from the physician's referral.

### 4c. Payer (I1, I2, I3)

1. Load the plan and its rule: [`insplan-florida-blue-myblue-hmo-2026.json`](../fhir-resources/durable/insurance-plans/insplan-florida-blue-myblue-hmo-2026.json), [`plandef-florida-blue-e0486-pa-rule.json`](../fhir-resources/durable/payer-rules/plan-definitions/plandef-florida-blue-e0486-pa-rule.json), [`lib-florida-blue-e0486-pa-logic.json`](../fhir-resources/durable/payer-rules/libraries/lib-florida-blue-e0486-pa-logic.json), [`questionnaire-florida-blue-e0486-pa-dtr.json`](../fhir-resources/durable/payer-rules/questionnaires/questionnaire-florida-blue-e0486-pa-dtr.json).
2. Offer the service in [`cds-hooks-discovery-florida-blue-e0486.json`](../fhir-resources/durable/cds-hooks/cds-hooks-discovery-florida-blue-e0486.json). The hook is `order-sign`. For `E0486`, answer that prior authorization is required and offer the form. **There is no sample answer card**; write one from the rule.
3. Accept the request ([`claim-e0486-priorauth.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-02/claim-e0486-priorauth.json)) and answer like [`claimresponse-e0486-priorauth-approved.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-02/claimresponse-e0486-priorauth-approved.json): approved, with a number and a validity period.
4. **At I3 (optional):** [`claimresponse-e0486-medical-adjudicated.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-03/claimresponse-e0486-medical-adjudicated.json) and [`eob-e0486-medical.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-03/eob-e0486-medical.json) show one way to pay the claim.

The rule library holds no executable logic, only a description and an invented link. A fixed answer is enough.

### 4d. Lab (I3)

Accept [`servicerequest-lab-fabrication.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-03/servicerequest-lab-fabrication.json) and its `Task` ([`task-lab-fabrication.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-03/task-lab-fabrication.json)). Refuse the work if there is no approval behind it. Return the device.

### 4e. Patient app

See [section 6](#6-patient-facing-app-all-interactions).

---

## 5. Stubs: the Minimum for a Missing Partner

| Missing partner | Minimum |
|---|---|
| **Sleep practice** | Sends the I1 referral, its `Task` and the resources they point to. Accepts the I4 update |
| **Dental practice** | Moves the one `Task` through its four versions. Returns the readiness assessment and the update |
| **Payer** | A fixed "authorization required" card; the form; a fixed approval with a number |
| **Lab** | Accepts the order; returns a device with a lot and serial number |
| **Patient app** | Shows one line of text for each of the four milestones, and nothing for the rest |

---

## 6. Patient-Facing App (all interactions)

The app does the same thing throughout: subscribe once, then turn status changes into plain words.

1. **Subscribe twice.** [`subscription-maya-uc05-milestones.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/base/subscriptions/subscription-maya-uc05-milestones.json) follows the `Task` at the dental practice, on the ODE status topic. [`subscription-maya-uc05-referral-closed.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/base/subscriptions/subscription-maya-uc05-referral-closed.json) follows the referral itself at the sleep practice. It is a plain FHIR R4 `Subscription`, because the ODE topic covers the `Task` only.
2. **Translate** the changes into messages. Maya never sees codes.
3. **Read** her records through the practices' and the plan's patient access services. This needs SMART App Launch.

| When | What Maya sees | What drives it |
|---|---|---|
| I1 (03-13) | "Referral sent to First Coast Dental Sleep Center." | [`task-uc05-dental-referral.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-01/task-uc05-dental-referral.json): `requested`, `referral-sent` |
| I2 (03-16) | **Nothing** for the acceptance | [`task-uc05-dental-referral-accepted.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-02/task-uc05-dental-referral-accepted.json) |
| I2 (03-18, 03-19) | **Nothing** for the assessment or the request | — |
| I2 (03-20) | "Oral appliance approved — ready for fabrication." | [`task-uc05-dental-referral-pa-approved.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-02/task-uc05-dental-referral-pa-approved.json): `in-progress`, `pa-approved`. The exact text is in [`communicationrequest-patient-pa-approved.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-02/communicationrequest-patient-pa-approved.json) |
| I3 | **No referral notification.** The paid claim may appear in the plan's records after 04-21 | [`eob-e0486-medical.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-03/eob-e0486-medical.json) |
| I4 (05-18) | "Your dental treatment is complete. Your sleep doctor will check the results." | [`task-uc05-dental-referral-completed.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-04/task-uc05-dental-referral-completed.json): `completed`, `outcome-final`. The letter itself, [`communication-dental-to-sleep-update.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-04/communication-dental-to-sleep-update.json), is between clinicians |
| I4 (05-25) | "Your oral appliance referral is complete." | [`servicerequest-sleep-to-dental-referral-completed.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-04/servicerequest-sleep-to-dental-referral-completed.json): the `ServiceRequest` is `completed` |

**Test two things on purpose:**

- **Silence.** The app must not turn office traffic into messages. The second subscription also fires when the referral is created or changed: show a message only when its status becomes `completed`. The lab's `Task` ([`task-lab-fabrication.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-03/task-lab-fabrication.json)) is Maya's too, but it has no referral number, so the ODE topic does not fire for it. An app that searches all her `Task`s must leave it out.
- **Two endings.** "Dental treatment complete" and "referral complete" are a week apart and come from two servers. The app must not show the second early.

---

## 7. Interaction 1: The Mask Didn't Work

[Story](../use-cases/UC05-Sleep-apnea/interactions/uc05-i1-the-mask-didnt-work.md) · 2026-03-13 · Sleep practice, payer, dental practice, patient app

### Part A — Running it

1. Load the durable and base files ([section 11](#11-resource-index)).
2. Load the background: sleep test, PAP record, diagnosis.
3. Sign the order. The plan answers.
4. Send the referral, the `Task` and the `Provenance`.

### Part B — Only this interaction

This is the first one, so nothing comes before it. **Receiving side only?** Load [`interaction-01-bundle.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-01/interaction-01-bundle.json) and check that your system shows the referral, the reason, the sleep results and the coverage.

### You are done when

- [ ] The plan's answer appears while the order is being signed, and names the dental assessment.
- [ ] The dental practice has the referral, with REI 22.6 and the PAP record, without asking for them.
- [ ] The order and the referral are two records on the receiving side.
- [ ] Nothing in the dental system says that the dentist diagnosed the apnea.

### Resource Index — [`interaction-01/`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-01/)

| File | Type | Purpose |
|---|---|---|
| [`servicerequest-sleep-to-dental-referral.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-01/servicerequest-sleep-to-dental-referral.json) | ServiceRequest | **The referral** |
| [`task-uc05-dental-referral.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-01/task-uc05-dental-referral.json) | Task | **Its status:** `requested`, `referral-sent` |
| [`servicerequest-oral-appliance-order.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-01/servicerequest-oral-appliance-order.json) | ServiceRequest | The physician's order for `E0486` |
| [`provenance-sleep-to-dental-referral.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-01/provenance-sleep-to-dental-referral.json) | Provenance | Who wrote and sent the referral |
| [`encounter-sleep-followup-oat-decision.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-01/encounter-sleep-followup-oat-decision.json) | Encounter | The follow-up visit, March 13 |
| [`condition-maya-osa.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-01/condition-maya-osa.json) | Condition | Sleep apnea, `G47.33`, moderate |
| [`servicerequest-initial-hsat.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-01/servicerequest-initial-hsat.json) | ServiceRequest | Order for the first sleep test |
| [`procedure-initial-hsat.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-01/procedure-initial-hsat.json) | Procedure | The first sleep test, done |
| [`diagnosticreport-initial-hsat.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-01/diagnosticreport-initial-hsat.json) | DiagnosticReport | Its report |
| [`observation-initial-rei.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-01/observation-initial-rei.json) | Observation | REI 22.6 per hour |
| [`observation-initial-oxygen-nadir.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-01/observation-initial-oxygen-nadir.json) | Observation | Lowest oxygen 83% |
| [`observation-epworth-initial.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-01/observation-epworth-initial.json) | Observation | Epworth score 15 |
| [`documentreference-initial-hsat-report.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-01/documentreference-initial-hsat-report.json) | DocumentReference | Link to the PDF report |
| [`devicerequest-apap-trial.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-01/devicerequest-apap-trial.json) | DeviceRequest | The PAP trial, 21 nights |
| [`observation-pap-nights-monitored.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-01/observation-pap-nights-monitored.json) | Observation | 21 nights recorded |
| [`observation-pap-nights-used.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-01/observation-pap-nights-used.json) | Observation | Used on 9 nights |
| [`observation-pap-nights-over-four-hours.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-01/observation-pap-nights-over-four-hours.json) | Observation | More than four hours on 3 nights |
| [`observation-pap-intolerance.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-01/observation-pap-intolerance.json) | Observation | Not tolerated, with three reasons |
| [`documentreference-pap-adherence.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-01/documentreference-pap-adherence.json) | DocumentReference | Link to the machine's report |

---

## 8. Interaction 2: Two Offices, One Request

[Story](../use-cases/UC05-Sleep-apnea/interactions/uc05-i2-two-offices-one-request.md) · 2026-03-16 to 03-20 · Dental practice, sleep practice, payer, patient app

### Part A — Continuing from interaction 1

1. Accept the referral: update the `Task` and make Dr. Mercer the owner.
2. Record the visit, the eight findings, the radiograph and the scans.
3. Issue the readiness assessment.
4. Open the plan's form and answer it: 18 questions.
5. Submit the request. Receive the approval.
6. Update the same `Task`: the assessment and the approval are its results.

### Part B — Only this interaction

Load [`interaction-01-bundle.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-01/interaction-01-bundle.json) as the starting state. You are not testing it. **Payer only?** You also need the request to arrive: take [`claim-e0486-priorauth.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-02/claim-e0486-priorauth.json) and what it points to from [`interaction-02-bundle.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-02/interaction-02-bundle.json).

### You are done when

- [ ] The request points to evidence from both offices, and every reference finds its resource.
- [ ] The payer can tell the ordering physician from the rendering dentist.
- [ ] The three findings with the value `false` are shown as good news: no infection, no unstable teeth, no jaw joint contraindication.
- [ ] The approval number `AUTH-UC05-E0486-260320` is stored where interaction 3 can use it.
- [ ] The sleep practice sees that the referral was accepted, and by whom.
- [ ] Maya gets one message.

**Note on the form.** Questions 9 to 11 ask the opposite way round: "No active periodontal infection" is answered `true`. The matching `Observation` says `false` to "active periodontal infection". Both mean the same. Do not copy the value across.

**Note on amounts.** The zero amounts in the request and approval are placeholders.

### Resource Index — [`interaction-02/`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-02/)

| File | Type | Purpose |
|---|---|---|
| [`task-uc05-dental-referral-accepted.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-02/task-uc05-dental-referral-accepted.json) | Task | **The dental practice accepts,** March 16. Second version of the same `Task`. In no bundle |
| [`encounter-dental-oat-readiness.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-02/encounter-dental-oat-readiness.json) | Encounter | The assessment visit, March 18 |
| [`diagnosticreport-oat-readiness.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-02/diagnosticreport-oat-readiness.json) | DiagnosticReport | **The readiness assessment** |
| [`observation-no-active-periodontal-infection.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-02/observation-no-active-periodontal-infection.json) | Observation | Active periodontal infection: `false` |
| [`observation-no-unstable-dentition.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-02/observation-no-unstable-dentition.json) | Observation | Unstable dentition: `false` |
| [`observation-no-tmj-contraindication.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-02/observation-no-tmj-contraindication.json) | Observation | TMJ contraindication: `false` |
| [`observation-adequate-protrusive-range.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-02/observation-adequate-protrusive-range.json) | Observation | Protrusive range adequate: `true` |
| [`observation-adequate-appliance-retention.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-02/observation-adequate-appliance-retention.json) | Observation | Appliance retention adequate: `true` |
| [`observation-periodontal-status.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-02/observation-periodontal-status.json) | Observation | Periodontal status: stable |
| [`observation-missing-teeth-assessment.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-02/observation-missing-teeth-assessment.json) | Observation | Missing teeth: retention not compromised |
| [`observation-mandibular-range-of-motion.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-02/observation-mandibular-range-of-motion.json) | Observation | Range of motion: adequate for titration |
| [`imagingstudy-panoramic.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-02/imagingstudy-panoramic.json) | ImagingStudy | Panoramic radiograph (`D0330`): description and link |
| [`documentreference-panoramic-report.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-02/documentreference-panoramic-report.json) | DocumentReference | Link to the radiograph report |
| [`documentreference-digital-intraoral-scans.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-02/documentreference-digital-intraoral-scans.json) | DocumentReference | Links to three scan files |
| [`questionnaireresponse-e0486-pa-dtr.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-02/questionnaireresponse-e0486-pa-dtr.json) | QuestionnaireResponse | The 18 answers |
| [`claim-e0486-priorauth.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-02/claim-e0486-priorauth.json) | Claim | **The authorization request** |
| [`claimresponse-e0486-priorauth-approved.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-02/claimresponse-e0486-priorauth-approved.json) | ClaimResponse | **The approval** and its number |
| [`provenance-dental-pa-submission.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-02/provenance-dental-pa-submission.json) | Provenance | Who put the request together |
| [`task-uc05-dental-referral-pa-approved.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-02/task-uc05-dental-referral-pa-approved.json) | Task | Third version of the `Task`: `in-progress`, `pa-approved` |
| [`communicationrequest-patient-pa-approved.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-02/communicationrequest-patient-pa-approved.json) | CommunicationRequest | The message for Maya |

---

## 9. Interaction 3: One Device, Two Codes

[Story](../use-cases/UC05-Sleep-apnea/interactions/uc05-i3-one-device-two-codes.md) · 2026-03-23 to 05-18 · Dental practice, lab, payer (optional)

### Part A — Continuing from interaction 2

1. Send the lab order. It points to the approval and the scans.
2. Record the device, the delivery and the placement (`D9947`).
3. Build the claims-sharing package. **This is the tested artifact.**
4. Record the three adjustments (`D9948`).
5. Optional: create the medical claim and process the payment.

### Part B — Only this interaction

Load [`interaction-02-bundle.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-02/interaction-02-bundle.json). **Billing only?** You need just the approval, the device, the placement and the coverage. The package to compare with is [`eob-e0486-claims-sharing.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-03/eob-e0486-claims-sharing.json).

### You are done when

- [ ] The package has one line, with `E0486` and `D9947` together, no amounts, and the authorization number.
- [ ] The medical claim has one line, `E0486`. No line for `D9947` or `D9948`.
- [ ] The device can be found by its serial number, `UC05-MAD-000184`.
- [ ] The lab order is dated after the approval.
- [ ] The referral is still open.

**Do not mix up the two `ExplanationOfBenefit` files.** [`eob-e0486-claims-sharing.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-03/eob-e0486-claims-sharing.json) is a package to bill from: `queued`, no amounts. [`eob-e0486-medical.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-03/eob-e0486-medical.json) is the plan's result: `complete`, with amounts.

### Resource Index — [`interaction-03/`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-03/)

| File | Type | Purpose |
|---|---|---|
| [`servicerequest-lab-fabrication.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-03/servicerequest-lab-fabrication.json) | ServiceRequest | Order to the lab |
| [`task-lab-fabrication.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-03/task-lab-fabrication.json) | Task | The lab's work, completed April 1. Its own order number, not the referral's |
| [`device-maya-mandibular-advancement.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-03/device-maya-mandibular-advancement.json) | Device | The appliance, with lot and serial number |
| [`encounter-appliance-delivery.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-03/encounter-appliance-delivery.json) | Encounter | Delivery visit, April 6 |
| [`procedure-appliance-placement.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-03/procedure-appliance-placement.json) | Procedure | Placement, `D9947` |
| [`supplydelivery-appliance.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-03/supplydelivery-appliance.json) | SupplyDelivery | The device was handed over |
| [`encounter-titration-1.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-03/encounter-titration-1.json) | Encounter | Adjustment visit, April 20 |
| [`procedure-titration-1.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-03/procedure-titration-1.json) | Procedure | `D9948`, 4.0 mm |
| [`encounter-titration-2.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-03/encounter-titration-2.json) | Encounter | Adjustment visit, May 4 |
| [`procedure-titration-2.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-03/procedure-titration-2.json) | Procedure | `D9948`, 5.5 mm |
| [`encounter-titration-3.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-03/encounter-titration-3.json) | Encounter | Adjustment visit, May 18 |
| [`procedure-titration-3.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-03/procedure-titration-3.json) | Procedure | `D9948`, 6.5 mm |
| [`eob-e0486-claims-sharing.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-03/eob-e0486-claims-sharing.json) | ExplanationOfBenefit | **The claims-sharing package.** No amounts |
| [`provenance-e0486-medical-claim.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-03/provenance-e0486-medical-claim.json) | Provenance | What the package and claim were made from |
| [`claim-e0486-medical.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-03/claim-e0486-medical.json) | Claim | Optional: the medical claim |
| [`claimresponse-e0486-medical-adjudicated.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-03/claimresponse-e0486-medical-adjudicated.json) | ClaimResponse | Optional: the plan's decision and payment |
| [`eob-e0486-medical.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-03/eob-e0486-medical.json) | ExplanationOfBenefit | Optional: what Maya can see of it |

---

## 10. Interaction 4: Did It Work?

[Story](../use-cases/UC05-Sleep-apnea/interactions/uc05-i4-did-it-work.md) · 2026-05-18 to 05-25 · Dental practice, sleep practice, patient app

### Part A — Continuing from interaction 3

1. The dental practice sends the update and completes the `Task`.
2. The physician orders and files the second sleep test.
3. The physician records the conclusion.
4. The physician closes the referral. That file is separate and in no bundle.

### Part B — Only this interaction

Load [`interaction-03-bundle.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-03/interaction-03-bundle.json). **Closing a referral only?** The minimum is the referral, a `Task` that is `in-progress`, the first sleep test (22.6) and the device.

### You are done when

- [ ] The physician's system shows the two sleep tests side by side: 22.6 and 7.8 events per hour.
- [ ] The dentist's update and the physician's conclusion are two records by two authors.
- [ ] On May 18 the `Task` is completed and the referral is still active.
- [ ] On May 25 the physician, and nobody else, closes the referral.
- [ ] Maya gets two messages, one on each day.

### Resource Index — [`interaction-04/`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-04/)

| File | Type | Purpose |
|---|---|---|
| [`communication-dental-to-sleep-update.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-04/communication-dental-to-sleep-update.json) | Communication | **The dentist's update** |
| [`diagnosticreport-dental-treatment-update.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-04/diagnosticreport-dental-treatment-update.json) | DiagnosticReport | Its content |
| [`observation-patient-reported-sleep-improved.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-04/observation-patient-reported-sleep-improved.json) | Observation | Sleep: improved |
| [`observation-daytime-sleepiness-improved.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-04/observation-daytime-sleepiness-improved.json) | Observation | Daytime sleepiness: improved |
| [`observation-final-protrusive-setting.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-04/observation-final-protrusive-setting.json) | Observation | Final position: 6.5 mm |
| [`servicerequest-followup-hsat.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-04/servicerequest-followup-hsat.json) | ServiceRequest | Order for the second sleep test |
| [`procedure-followup-hsat.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-04/procedure-followup-hsat.json) | Procedure | The second test, with the appliance in place |
| [`diagnosticreport-followup-hsat.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-04/diagnosticreport-followup-hsat.json) | DiagnosticReport | Its report |
| [`observation-followup-rei.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-04/observation-followup-rei.json) | Observation | REI 7.8 per hour |
| [`observation-followup-oxygen-nadir.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-04/observation-followup-oxygen-nadir.json) | Observation | Lowest oxygen 90% |
| [`clinicalimpression-oat-effectiveness.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-04/clinicalimpression-oat-effectiveness.json) | ClinicalImpression | **The physician's conclusion:** effective |
| [`task-uc05-dental-referral-completed.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-04/task-uc05-dental-referral-completed.json) | Task | **Last version of the `Task`,** May 18: `completed`, `outcome-final` |
| [`servicerequest-sleep-to-dental-referral-completed.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-04/servicerequest-sleep-to-dental-referral-completed.json) | ServiceRequest | **The physician closes the referral,** May 25: `completed`. In no bundle |
| [`provenance-referral-loop-closure.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-04/provenance-referral-loop-closure.json) | Provenance | Who recorded the outcome and closed the referral |

---

## 11. Resource Index

**Load order:** durable, then base, then the interactions in order. **Shortcut:** one bundle holds everything up to its interaction.

| Bundle | Resources | Of which new |
|---|---:|---:|
| [`interaction-01-bundle.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-01/interaction-01-bundle.json) | 54 | — |
| [`interaction-02-bundle.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-02/interaction-02-bundle.json) | 72 | 18 |
| [`interaction-03-bundle.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-03/interaction-03-bundle.json) | 89 | 17 |
| [`interaction-04-bundle.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-04/interaction-04-bundle.json) | 101 | 12 |

Every entry uses `PUT`, so loading a bundle twice gives the same result. Load one use case per server or partition: some use cases share an `id`.

### Durable — [`../fhir-resources/durable/`](../fhir-resources/durable/) — load first

| File | Type | Purpose |
|---|---|---|
| [`org-river-city-sleep-medicine.json`](../fhir-resources/durable/organizations/org-river-city-sleep-medicine.json) | Organization | Sleep practice: refers and orders |
| [`org-first-coast-dental-sleep.json`](../fhir-resources/durable/organizations/org-first-coast-dental-sleep.json) | Organization | Dental practice: assesses, treats, bills |
| [`org-florida-blue-hmo.json`](../fhir-resources/durable/organizations/org-florida-blue-hmo.json) | Organization | Test payer |
| [`org-suncoast-oral-appliance-lab.json`](../fhir-resources/durable/organizations/org-suncoast-oral-appliance-lab.json) | Organization | Lab that makes the appliance |
| [`pract-priya-nanduri.json`](../fhir-resources/durable/practitioners/pract-priya-nanduri.json) | Practitioner | Dr. Nanduri, sleep physician |
| [`pract-daniel-mercer.json`](../fhir-resources/durable/practitioners/pract-daniel-mercer.json) | Practitioner | Dr. Mercer, dentist |
| [`loc-river-city-sleep-medicine.json`](../fhir-resources/durable/locations/loc-river-city-sleep-medicine.json) | Location | Where the sleep practice is |
| [`loc-first-coast-dental-sleep.json`](../fhir-resources/durable/locations/loc-first-coast-dental-sleep.json) | Location | Where the dental practice is |
| [`loc-suncoast-oral-appliance-lab.json`](../fhir-resources/durable/locations/loc-suncoast-oral-appliance-lab.json) | Location | Where the lab is (no street address, on purpose) |
| [`endpoint-river-city-sleep-medicine.json`](../fhir-resources/durable/endpoints/endpoint-river-city-sleep-medicine.json) | Endpoint | Invented address of the sleep practice's FHIR server |
| [`endpoint-first-coast-dental-sleep.json`](../fhir-resources/durable/endpoints/endpoint-first-coast-dental-sleep.json) | Endpoint | Invented address of the dental practice's FHIR server |
| [`endpoint-florida-blue-hmo.json`](../fhir-resources/durable/endpoints/endpoint-florida-blue-hmo.json) | Endpoint | Invented address of the test payer |
| [`endpoint-suncoast-oral-appliance-lab.json`](../fhir-resources/durable/endpoints/endpoint-suncoast-oral-appliance-lab.json) | Endpoint | Invented address of the lab |
| [`hs-river-city-sleep-medicine.json`](../fhir-resources/durable/healthcare-services/hs-river-city-sleep-medicine.json) | HealthcareService | Directory entry: sleep medicine, in network (test assumption) |
| [`hs-first-coast-dental-sleep.json`](../fhir-resources/durable/healthcare-services/hs-first-coast-dental-sleep.json) | HealthcareService | Directory entry: dental sleep medicine, in network (test assumption) |
| [`insplan-florida-blue-myblue-hmo-2026.json`](../fhir-resources/durable/insurance-plans/insplan-florida-blue-myblue-hmo-2026.json) | InsurancePlan | The plan and its `E0486` benefit |
| [`plandef-florida-blue-e0486-pa-rule.json`](../fhir-resources/durable/payer-rules/plan-definitions/plandef-florida-blue-e0486-pa-rule.json) | PlanDefinition | The rule: `E0486` needs prior authorization |
| [`lib-florida-blue-e0486-pa-logic.json`](../fhir-resources/durable/payer-rules/libraries/lib-florida-blue-e0486-pa-logic.json) | Library | Description of the rule's logic; not executable |
| [`questionnaire-florida-blue-e0486-pa-dtr.json`](../fhir-resources/durable/payer-rules/questionnaires/questionnaire-florida-blue-e0486-pa-dtr.json) | Questionnaire | The plan's form, 18 questions |
| [`org-riverbend-family-health.json`](../fhir-resources/durable/endpoints/org-riverbend-family-health.json) | Organization | Primary care practice |
| [`loc-riverbend-family-health.json`](../fhir-resources/durable/endpoints/loc-riverbend-family-health.json) | Location | Where the primary care practice is |
| [`endpoint-riverbend-family-health.json`](../fhir-resources/durable/endpoints/endpoint-riverbend-family-health.json) | Endpoint | Invented address of the primary care practice |
| [`pract-elena-ruiz.json`](../fhir-resources/durable/endpoints/pract-elena-ruiz.json) | Practitioner | Dr. Ruiz, primary care physician |
| [`cds-hooks-discovery-florida-blue-e0486.json`](../fhir-resources/durable/cds-hooks/cds-hooks-discovery-florida-blue-e0486.json) | CDS Hooks service description | The plan's `order-sign` service |

The CDS Hooks file is not a FHIR resource and is in no bundle. The four Riverbend and Dr. Ruiz files are all in the `endpoints/` folder, although only one of them is an `Endpoint`.

### Base — [`../fhir-resources/purpose-built/uc05-sleep-apnea/base/`](../fhir-resources/purpose-built/uc05-sleep-apnea/base/) — load second

| File | Type | Purpose |
|---|---|---|
| [`servicerequest-pcp-to-sleep-antecedent.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/base/antecedent-referral/servicerequest-pcp-to-sleep-antecedent.json) | ServiceRequest | The earlier primary care referral. Background only |
| [`careteam-maya-osa.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/base/care-team/careteam-maya-osa.json) | CareTeam | Primary care, sleep physician, dentist |
| [`condition-maya-hypertension.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/base/conditions/condition-maya-hypertension.json) | Condition | High blood pressure |
| [`condition-maya-obesity.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/base/conditions/condition-maya-obesity.json) | Condition | Obesity |
| [`consent-maya-cross-provider-exchange.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/base/consent/consent-maya-cross-provider-exchange.json) | Consent | Her permission to share between the two practices |
| [`coverage-maya-torres-myblue-hmo.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/base/coverage/coverage-maya-torres-myblue-hmo.json) | Coverage | Her medical plan |
| [`patient-maya-torres.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/base/patients/patient-maya-torres.json) | Patient | Maya, with a record number from each practice |
| [`role-daniel-mercer-dental-sleep.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/base/practitioner-roles/role-daniel-mercer-dental-sleep.json) | PractitionerRole | Dr. Mercer at First Coast |
| [`role-elena-ruiz-pcp.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/base/practitioner-roles/role-elena-ruiz-pcp.json) | PractitionerRole | Dr. Ruiz at Riverbend |
| [`role-priya-nanduri-sleep.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/base/practitioner-roles/role-priya-nanduri-sleep.json) | PractitionerRole | Dr. Nanduri at River City |
| [`subscription-maya-uc05-milestones.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/base/subscriptions/subscription-maya-uc05-milestones.json) | Subscription | Maya's app follows the `Task` |
| [`subscription-maya-uc05-referral-closed.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/base/subscriptions/subscription-maya-uc05-referral-closed.json) | Subscription | Maya's app follows the referral, to know when the physician closes it |

---

## 12. What You Need to Run This

- **A FHIR R4 server**, for example HAPI FHIR. Load one file with `PUT [base]/{type}/{id}`, or a bundle with `POST [base]`.
- **CRD:** an HTTP client can send the `order-sign` call. A real EHR is not needed.
- **Validation:** the HL7 FHIR Validator, against the profile in each file's `meta.profile`. Files without one are checked against base FHIR only.
- **Images and scans:** the files hold links and descriptions. The links use `example.org` and lead nowhere. To test image viewing, put your own sample image behind your own link. [`imagingstudy-panoramic.json`](../fhir-resources/purpose-built/uc05-sleep-apnea/interactions/interaction-02/imagingstudy-panoramic.json) shows the identifiers.
- **Patient app sign-in:** register with each server before the event. Never put a real secret in this repository.

---

## 13. If Something Doesn't Match

These are known. Do not work around them silently, and do not report them as new.

| What you may notice | Why |
|---|---|
| In the interaction 4 bundle the referral is still `active` | On purpose. The physician closes it afterwards, with a separate file |
| The lab `Task` declares no COW profile | It has what COW asks for, but was not validated against it |
| Codes from `https://uc05.ohia.example.org/…` | No verified standard code was found |
| REI has text and no code | LOINC 2.83 has none |
| STOP-Bang score is only in a sentence | It is background and not tested |
| No appointment | Not built |
| Several files declare no profile | None was verified as fitting |
| Adjustment visits do not point to the referral | Only the assessment and the delivery visit say why they took place |

Anything else is useful feedback. Please report it.
