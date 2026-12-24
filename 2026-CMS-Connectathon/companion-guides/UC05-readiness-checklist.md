# UC05 Readiness Checklist

Use this before the event. It says what your system must be able to do, interaction by interaction, because each role has different work at different moments. The [companion guide](UC05-companion-guide.md) says how to load the data and what a good result looks like.

**Only testing one part?** Check the "Everyone" list and the interaction you will run.

---

## Everyone

- [ ] The FHIR server is empty, or UC05 has its own partition.
- [ ] The bundle for your starting state loads without errors.
- [ ] You match the referral on its number `REF-2026-UC05-001`.
- [ ] You update one referral `Task`. You never create a second one.
- [ ] You know that all people, prices and plan rules are invented.

---

## Interaction 1: order and referral (2026-03-13)

This interaction has **two separate paths**. One can work while the other fails.

### Path A — Asking the plan

**Payer**
- [ ] Offers an `order-sign` service like [`cds-hooks-discovery-florida-blue-e0486.json`](../fhir-resources/durable/cds-hooks/cds-hooks-discovery-florida-blue-e0486.json)
- [ ] Answers an order for `E0486` with "prior authorization required" and names the dental assessment

**Sleep practice / EHR**
- [ ] Calls the service while the order is being signed
- [ ] Shows the answer to the physician before the referral goes out

### Path B — Referring to the dentist

**Sleep practice / EHR**
- [ ] Sends the referral and its `Task` together, with every resource they point to
- [ ] Keeps the order and the referral as two records

**Dental practice / PMS**
- [ ] Accepts and stores the referral, the `Task` and the clinical data
- [ ] Shows the reason, the sleep results, the PAP history and the coverage to the dentist
- [ ] Does not change the referral

---

## Interaction 2: assessment and prior authorization (2026-03-16 to 03-20)

**Dental practice / PMS**
- [ ] Accepts the referral: `Task` `accepted`, with an owner
- [ ] Records each finding separately, including the ones that are `false`
- [ ] Opens the plan's form (DTR) and fills in what is already known
- [ ] Sends the request (PAS) with links to evidence from both offices
- [ ] Reads the approval and stores its number and validity period
- [ ] Updates the same `Task` to `in-progress`, `pa-approved`

**Sleep practice / EHR**
- [ ] Shows that the referral was accepted, and by whom

**Payer**
- [ ] Serves [`questionnaire-florida-blue-e0486-pa-dtr.json`](../fhir-resources/durable/payer-rules/questionnaires/questionnaire-florida-blue-e0486-pa-dtr.json)
- [ ] Accepts the request and follows its links
- [ ] Tells the ordering physician from the rendering dentist
- [ ] Returns a decision with a number

---

## Interaction 3: appliance and billing (2026-03-23 to 05-18)

**Dental practice / PMS**
- [ ] Orders from the lab only after approval
- [ ] Records the device with lot and serial number, the delivery and the adjustments
- [ ] Builds a claims-sharing package with one line, `E0486` and `D9947`, no amounts, and the authorization number
- [ ] Leaves the referral open

**Lab**
- [ ] Accepts the order, finds the approval behind it, and returns the device

**Payer or billing system (optional)**
- [ ] Makes one claim line from the package
- [ ] Does not pay for `D9947` or `D9948` as well

---

## Interaction 4: outcome and closing (2026-05-18 to 05-25)

**Dental practice / PMS**
- [ ] Sends the treatment update to the physician
- [ ] Completes the `Task` with that update, and leaves the referral alone
- [ ] Does not state that the sleep apnea is controlled

**Sleep practice / EHR**
- [ ] Receives the update and files it for the physician
- [ ] Records the second sleep test so that it can be compared with the first
- [ ] Records its own conclusion
- [ ] Keeps the referral open when the `Task` completes
- [ ] Closes the referral itself, after the second sleep test

---

## Patient App (all interactions)

- [ ] Both subscriptions are in place before interaction 1
- [ ] Shows a message for `referral-sent`, `pa-approved` and `outcome-final`, and one when the referral itself is completed
- [ ] Shows **nothing** for the acceptance, the assessment, the request, the lab order or the dentist's letter
- [ ] Shows one referral, and does not call it complete before May 25
- [ ] Uses plain words, never a code

---

## What Was Verified

| Statement | Basis |
|---|---|
| Files, dates, values and numbers in this checklist | Compared with the test data |
| Hook name, form, plan rule | Read from the files. They are invented, not Florida Blue policy |
| The steps, run between real systems | **Not done yet** |
| Clinical content | **Not reviewed by a clinician** |
