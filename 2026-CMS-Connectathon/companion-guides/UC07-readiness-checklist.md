# UC07 Readiness Checklist

See the [companion guide](UC07-companion-guide.md) for files and expected results. To test one interaction, complete "All participants" and that interaction.

---

## All participants

- [ ] FHIR server is empty, or UC07 has its own partition
- [ ] Starting bundle loads without errors
- [ ] Referral is matched on `REF-2026-UC07-001`
- [ ] One referral `Task` is updated through the workflow

---

## Interaction 1: The Handoff (2026-07-08)

### Path A — Referral and radiographs

**Pediatric practice / PMS**
- [ ] Sends the referral, `Task` and referenced resources together, without images inside
- [ ] Sends asthma and the three medications with the referral
- [ ] Offers SMART Imaging Access: capability `smart-imaging-access`, a token for `system/ImagingStudy.rs`
- [ ] Serves both radiographs as DICOM by WADO-RS
- [ ] Refuses a retrieval without a token
- [ ] Offers the ARex copies (fallback)

**Restorative practice / PMS**
- [ ] Stores the referral, `Task` and clinical data
- [ ] Retrieves both DICOM images and displays them
- [ ] Checks patient and UIDs against the `ImagingStudy`
- [ ] Retrieves the ARex copies when the DICOM server cannot be reached

**Patient app**
- [ ] Subscription is active on the restorative practice's server before the referral is sent
- [ ] Displays "Joe's referral was sent to Dr. Garcia."

### Path B — Notice to the payer

**Pediatric practice / PMS**
- [ ] Sends the `Communication` with the referral identifier

**Payer**
- [ ] Stores the notice and finds it by referral identifier

---

## Interaction 2: Three Procedures, One Authorization (2026-07-09 to 07-15)

### Path A — The plan's record

**Payer**
- [ ] Returns Joe's coverage and two earlier visits, without amounts
- [ ] Returns nothing to a practice whose attribution list does not hold Joe

**Restorative practice / PMS**
- [ ] Finds Joe by Medicaid ID and displays the two visits

### Path B — Prior authorization

**Restorative practice / PMS**
- [ ] Calls the `order-sign` service with the three procedures
- [ ] Completes the payer form (DTR)
- [ ] Publishes the clinical notes and radiograph copies as an ARex manifest
- [ ] Submits one prior authorization (PAS) with three lines
- [ ] Stores the authorization number and validity period
- [ ] Books the appointment and sets the `Task` to `appointment-booked`, with an owner

**Payer**
- [ ] Returns prior authorization required, with clinical notes and images listed
- [ ] Retrieves each document and checks its digest
- [ ] Refuses a document with a wrong digest
- [ ] Returns a result for each line, an authorization number and 180 days of validity

**Patient app**
- [ ] Displays "Joe's treatment is approved. Appointment July 22 at 9:30."

---

## Interaction 3: Linda Says Yes (2026-07-22)

**Restorative practice / PMS**
- [ ] Checks eligibility on the day of treatment
- [ ] Displays asthma and the three medications
- [ ] Records the consent with Linda Castle as the person who consents
- [ ] Records three procedures on tooth #4, each with the authorization number

**Payer**
- [ ] Returns active coverage and the authorization on file

---

## Interaction 4: Closing the Loop (2026-07-22)

**Restorative practice / PMS**
- [ ] Sends the summary, clinical note, care plan and thank-you note
- [ ] Serves the post-operative radiograph as DICOM by SMART Imaging Access
- [ ] Offers the ARex copy (fallback)
- [ ] Sends the `Task` as `completed`, `outcome-final`, in the package
- [ ] Sets the same on its own server once the package is accepted
- [ ] Returns the referral as received (`active`)

**Pediatric practice / PMS**
- [ ] Files the clinical items in the chart, and the thank-you note apart from them
- [ ] Retrieves the post-operative DICOM image and displays it
- [ ] Sets the referral to `completed`

**Patient app**
- [ ] Displays "Joe's treatment is complete. Dr. Parker has the report."

---

## Interaction 5: Billing Two Practices (2026-07-23)

**Pediatric practice / PMS**
- [ ] Submits its claim: evaluation and two radiographs

**Restorative practice / PMS**
- [ ] Submits its claim: three procedures, with the authorization number

**Payer**
- [ ] Matches the authorization number and the referral notice to the claims
- [ ] Returns a payment (835) for each claim

---

## Interaction 6: Patient Access (2026-07-28)

**Payer**
- [ ] Finds Joe by the online member ID
- [ ] Returns his coverage and both paid claims, with amounts

**Pediatric practice, restorative practice / PMS**
- [ ] Lets Linda sign in for Joe
- [ ] Serves Joe's radiographs to the app (`patient/ImagingStudy.rs`)

**Patient app**
- [ ] Displays both claims, $0 owed, and the authorization number
- [ ] Retrieves and displays the three radiographs
- [ ] Displays no message for the claims

---

## Status

- Test data checked against this document.
- Not yet run between live systems.
- The OHIA test server cannot serve DICOM images or send Linda's messages yet. See [section 8](UC07-companion-guide.md#8-the-ohia-test-server) of the companion guide.
- Clinical content needs clinician review.
