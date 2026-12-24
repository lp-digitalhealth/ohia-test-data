# UC05 Readiness Checklist

See the [companion guide](UC05-companion-guide.md) for files and expected results. To test one interaction, complete "All participants" and that interaction.

---

## All participants

- [ ] FHIR server is empty, or UC05 has its own partition
- [ ] Starting bundle loads without errors
- [ ] Referral is matched on `REF-2026-UC05-001`
- [ ] One referral `Task` is updated through the workflow

---

## Interaction 1: Order and Referral (2026-03-13)

### Path A — Coverage requirements

**Payer**
- [ ] Exposes the `order-sign` service ([`cds-hooks-discovery-florida-blue-e0486.json`](../fhir-resources/durable/cds-hooks/cds-hooks-discovery-florida-blue-e0486.json))
- [ ] Returns prior authorization required for `E0486`, with the dental candidacy assessment listed

**Sleep practice / EHR**
- [ ] Calls the service at order signing
- [ ] Displays the response to the physician

### Path B — Referral

**Sleep practice / EHR**
- [ ] Sends the referral, `Task` and referenced resources together

**Dental practice / PMS**
- [ ] Stores the referral, `Task` and clinical data
- [ ] Displays the referral reason, HSAT results, PAP history and coverage

---

## Interaction 2: Assessment and Prior Authorization (2026-03-16 to 03-20)

**Dental practice / PMS**
- [ ] Sets the `Task` to `accepted`, with an owner
- [ ] Records each dental finding as a discrete `Observation`, including `false` values
- [ ] Completes the payer form (DTR)
- [ ] Submits the prior authorization (PAS) with evidence from both practices
- [ ] Stores the authorization number and validity period
- [ ] Sets the `Task` to `in-progress`, `pa-approved`

**Sleep practice / EHR**
- [ ] Displays the referral acceptance and owner

**Payer**
- [ ] Serves [`questionnaire-florida-blue-e0486-pa-dtr.json`](../fhir-resources/durable/payer-rules/questionnaires/questionnaire-florida-blue-e0486-pa-dtr.json)
- [ ] Accepts the request and resolves its references
- [ ] Returns a decision with an authorization number

---

## Interaction 3: Delivery, Titration and Billing (2026-03-23 to 05-18)

**Dental practice / PMS**
- [ ] Sends the lab order after approval
- [ ] Records the device (lot, serial number), delivery and titrations
- [ ] Creates a claims-sharing package with one line (`E0486`, `D9947`), no amounts, and the authorization number

**Lab**
- [ ] Receives the order and returns the device

**Payer or billing system (optional)**
- [ ] Generates one claim line, `E0486`, from the package

---

## Interaction 4: Follow-up and Closure (2026-05-18 to 05-25)

**Dental practice / PMS**
- [ ] Sends the treatment update
- [ ] Sets the `Task` to `completed`

**Sleep practice / EHR**
- [ ] Receives the treatment update; referral remains `active`
- [ ] Records the repeat HSAT and clinical impression
- [ ] Sets the referral to `completed`

---

## Patient App

- [ ] Both subscriptions are active before Interaction 1
- [ ] Displays four notifications: referral sent, authorization approved, dental treatment complete, referral complete
- [ ] Displays no other notifications

---

## Status

- Test data checked against this document.
- Not yet run between live systems.
- Clinical content needs clinician review.
