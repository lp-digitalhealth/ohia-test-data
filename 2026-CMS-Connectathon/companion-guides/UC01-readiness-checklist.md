# UC01 Readiness Checklist

See the [companion guide](UC01-companion-guide.md) for files and expected results. To test one interaction, complete "All participants" and that interaction.

---

## All participants

- [ ] FHIR server is empty, or UC01 has its own partition
- [ ] Starting bundle loads without errors
- [ ] Referral is matched on `REF-2026-UC01-001`
- [ ] One referral `Task` is updated through the workflow

---

## Interaction 1: Order, Coverage Requirements and Referral (2026-07-06 to 07-07)

### Path A — Coverage requirements

**Payer**
- [ ] Exposes the `order-sign` service ([`cds-hooks-discovery-ibx.json`](../fhir-resources/durable/cds-hooks/cds-hooks-discovery-ibx.json))
- [ ] Returns prior authorization required for `77301` and `77338`
- [ ] Serves [`questionnaire-ibx-imrt-pa-dtr.json`](../fhir-resources/durable/payer-rules/questionnaires/questionnaire-ibx-imrt-pa-dtr.json)

**Cancer center / EHR**
- [ ] Calls the service at order signing and displays the response
- [ ] Opens the questionnaire from the response (SMART App Launch)
- [ ] Saves the questionnaire as `in-progress`, with item 4 unanswered

### Path B — Referral

**Cancer center / EHR**
- [ ] Sends the referral, `Task` and referenced resources together, or sends the [HL7 v2 order](../hl7v2/README.md) to a bridge
- [ ] Displays the acceptance and owner

**Bridge (optional)**
- [ ] Converts the HL7 v2 order to the ODE referral and `Task`

**Dental practice / PMS**
- [ ] Stores the referral, `Task` and clinical data
- [ ] Displays the diagnosis, stage, radiation plan and penicillin allergy
- [ ] Displays three medicines, with John as the source
- [ ] Sets the `Task` to `accepted`, with an owner

---

## Interaction 2: Oral Evaluation and Dose (2026-07-09 to 07-10)

**Dental practice / PMS**
- [ ] Records the three dental findings as text, by tooth
- [ ] Adds the dose request to `Task.note`
- [ ] Displays the dose with its unit, and that it is an estimate

**Cancer center / EHR**
- [ ] Displays the request
- [ ] Returns the dose as an `Observation` for tooth #30

---

## Interaction 3: Extractions and Report (2026-07-14 to 07-28)

**Dental practice / PMS**
- [ ] Sets the `Task` to `in-progress` at the extractions
- [ ] Records each extraction by tooth
- [ ] Sends [`diagnosticreport-oral-evaluation.json`](../fhir-resources/purpose-built/uc01-medical-to-dental/interactions/interaction-03/diagnosticreport-oral-evaluation.json)
- [ ] Sets the `Task` to `completed`, with the report as output

**Cancer center / EHR**
- [ ] Displays the report and its outcome
- [ ] Sets the referral to `completed`

---

## Interaction 4: Prior Authorization (2026-07-29 to 08-04)

**Cancer center / EHR**
- [ ] Completes the saved questionnaire with the oral evaluation report
- [ ] Submits the prior authorization (PAS) with five attachments
- [ ] Stores the authorization number and validity period

**Payer**
- [ ] Accepts the request and resolves its references
- [ ] Returns a decision for each service, with an authorization number
- [ ] Makes the decision available to John's app (PDex)

---

## Patient App

- [ ] Subscription is active before the acceptance
- [ ] Displays three notifications: referral accepted, report sent, radiation approved
- [ ] Displays nothing for the dose request or the start of dental treatment

---

## Status

- Test data checked against this document.
- Not yet run between live systems.
- Clinical content needs clinician review.
