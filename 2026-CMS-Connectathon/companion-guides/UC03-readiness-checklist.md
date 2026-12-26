# UC03 Readiness Checklist

See the [companion guide](UC03-companion-guide.md) for files and expected results. To test one interaction, complete "All participants" and that interaction.

---

## All participants

- [ ] FHIR server is empty, or UC03 has its own partition
- [ ] Starting bundle loads without errors
- [ ] Referral is matched on `REF-2026-UC03-001`
- [ ] One referral `Task` is updated through the workflow

---

## Interaction 1: Assessment and Referral (2026-05-14 to 05-19)

**Pediatric practice / EHR**
- [ ] Sends the referral, `Task` and referenced resources together, to the HIE
- [ ] Displays the acceptance, owner and appointment

**HIE**
- [ ] Routes the referral and keeps a record of who sent it and who received it
- [ ] Does not change the content

**Dental plan (BeneCare)**
- [ ] Returns a pediatric dentist who takes HUSKY B and accepts new patients

**Dental practice / PMS**
- [ ] Stores the referral, `Task` and clinical data
- [ ] Displays the diabetes flag, insulin, CGM, pump and oral health assessment
- [ ] Sets the `Task` to `accepted`, with an owner and the appointment

---

## Interaction 2: Records (2026-08-06)

**Pediatric practice / EHR**
- [ ] Sends [`bundle-preencounter-records.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-02/bundle-preencounter-records.json) before the visit

**HIE**
- [ ] Delivers the records and records the routing

**Dental practice / PMS**
- [ ] Stores each record separately
- [ ] Updates records it already has
- [ ] Displays the insulin as reported by the family

---

## Interaction 3: Dental Visit and Prior Authorization (2026-08-13; approved 09-02)

**Dental practice / PMS**
- [ ] Sets the `Task` to `in-progress`
- [ ] Records the diagnosis as text
- [ ] Calls the `order-sign` service and displays the response
- [ ] Completes [`questionnaire-ctdhp-d4341-pa-dtr.json`](../fhir-resources/durable/payer-rules/questionnaires/questionnaire-ctdhp-d4341-pa-dtr.json)
- [ ] Submits the prior authorization (PAS) with the manifest for two images
- [ ] Serves both images until the manifest expires
- [ ] Stores the authorization number and validity period
- [ ] Keeps the order `active`

**Dental plan and payer (BeneCare, Gainwell)**
- [ ] Exposes the `order-sign` service ([`cds-hooks-discovery-ctdhp.json`](../fhir-resources/durable/cds-hooks/cds-hooks-discovery-ctdhp.json))
- [ ] Returns prior authorization required for `D4341`
- [ ] Accepts the request with a CDT code
- [ ] Gets an access token, retrieves both images and checks their digests
- [ ] Returns a decision for both quadrants, with an authorization number

**HIE**
- [ ] Routes the request and the answer

---

## Interaction 4: Reports (2026-08-13)

**Dental practice / PMS**
- [ ] Sends [`clinicalimpression-summary-pediatrician.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-04/clinicalimpression-summary-pediatrician.json) and [`clinicalimpression-summary-endocrinologist.json`](../fhir-resources/purpose-built/uc03-pediatric-referral/interactions/interaction-04/clinicalimpression-summary-endocrinologist.json)
- [ ] Sets the referral `Task` to `completed` after both are delivered

**HIE**
- [ ] Delivers each report to its own recipient

**Pediatric practice / EHR**
- [ ] Displays the diagnosis and care plan
- [ ] Sets the referral to `completed`

**Endocrinology practice / EHR**
- [ ] Accepts a report without an earlier referral
- [ ] Displays the flag and the request to review HbA1c

---

## Interaction 5: Claim Data (2026-08-14)

**Dental practice / PMS**
- [ ] Includes three completed services
- [ ] Leaves out `D4341` and any diagnosis code

**Payer (Gainwell)**
- [ ] Displays the three services and both providers

---

## Patient App

- [ ] Subscription is active before the referral is sent
- [ ] The parent signs in and sees Timothy's record
- [ ] Displays three notifications: referral created, appointment confirmed, summary available
- [ ] Displays nothing for the records, the prior authorization, the routing or the claim data

---

## Status

- Test data checked against this document.
- Not yet run between live systems.
- Dental content accepted by a dentist. Medical content needs review.
