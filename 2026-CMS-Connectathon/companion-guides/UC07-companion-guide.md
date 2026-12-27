# UC07 Companion Guide — DentaQuest Texas: Root Canal, Build-Up, and Crown with Prior Authorization

**Status:** Interactions 1–6 built in FHIR R4. No HL7 v2 messages. X12 messages are not in the test data. Not clinically reviewed.

| Role | Who |
|---|---|
| Patient | Joe Castle, 16, Austin, TX |
| Guardian | Linda Castle, Joe's mother |
| Referring | Dr. Mary Parker, DDS, pediatric dentistry (Joe's Main Dentist) |
| Receiving | Dr. Max Garcia, DDS, general dentistry |
| Payer | DentaQuest, Texas Medicaid dental plan (a real organization; synthetic rules and decisions) |

The clinicians and practices are fictional.

See also: [use case](../use-cases/UC07-Texas-Medicaid-Pediatric-RootCanal/UC07-Texas-Medicaid-Pediatric-RootCanal.md), [interactions](../use-cases/UC07-Texas-Medicaid-Pediatric-RootCanal/interactions/README.md), [readiness checklist](UC07-readiness-checklist.md), [FHIR data](../fhir-resources/purpose-built/uc07-pediatric-rootcanal/README.md), [stakeholder matrix](stakeholder-matrix.md).

---

## 0. Business Overview

- **[I1](../use-cases/UC07-Texas-Medicaid-Pediatric-RootCanal/interactions/uc07-i1-the-handoff.md):** Joe has pain on chewing at the upper right. Dr. Parker finds decay into the pulp and a periapical infection on tooth #4, a restorable tooth, refers him to Dr. Garcia for root canal therapy (D3320), a build-up (D2950) and a crown (D2740), and notifies DentaQuest. Dr. Garcia retrieves both radiographs as DICOM.
- **[I2](../use-cases/UC07-Texas-Medicaid-Pediatric-RootCanal/interactions/uc07-i2-three-procedures-one-authorization.md):** Dr. Garcia's practice reads DentaQuest's record of Joe and obtains one prior authorization for the three procedures. Notes and radiograph copies go by ARex.
- **[I3](../use-cases/UC07-Texas-Medicaid-Pediatric-RootCanal/interactions/uc07-i3-linda-says-yes.md):** Eligibility is checked again, Linda consents on Joe's behalf, and Dr. Garcia completes the treatment.
- **[I4](../use-cases/UC07-Texas-Medicaid-Pediatric-RootCanal/interactions/uc07-i4-closing-the-loop.md):** Dr. Garcia returns a summary, a clinical note and a separate thank-you note. Dr. Parker retrieves the post-operative radiograph as DICOM and closes the referral.
- **[I5](../use-cases/UC07-Texas-Medicaid-Pediatric-RootCanal/interactions/uc07-i5-billing-two-practices.md):** Both practices bill DentaQuest. The authorization number is on the restorative claim.
- **[I6](../use-cases/UC07-Texas-Medicaid-Pediatric-RootCanal/interactions/uc07-i6-patient-access.md):** Linda sees both claims from DentaQuest and retrieves Joe's radiographs from the practices.

---

## 1. Which IGs Apply

| Interaction | IGs in play |
|---|---|
| **I1 — The Handoff** | Da Vinci CDex (provider-to-provider referral push, **and** provider-to-payer notification to DentaQuest), IHE PCC 360X (delivery of the imaging reference), **SMART Imaging Access** (Dr. Garcia retrieves the DICOM images; draft 0.1.0), ARex (image copies, the fallback), Subscriptions Backport (Linda's message), US Core, ODE (under development) |
| **I2 — Three Procedures, One Authorization** | Da Vinci CRD (fires at treatment-plan order entry), Da Vinci DTR (retrieves and pre-populates DentaQuest's questionnaire), Da Vinci PAS (submits the bundled request, receives the `ClaimResponse`), **Da Vinci PDex Provider Access 2.2.0** (the receiving practice reads the plan's coverage and non-financial claims history for the member on its attribution list, before it submits; CARIN Blue Button 2.2.0 Oral **Basis** profile), ARex (Onyx Technology; draft v0.2.0, accepted by HL7's FAST to become an HL7 specification — delivers notes and images as a signed manifest), Subscriptions Backport (Linda's message) |
| **I3 — Linda Says Yes** | US Core (`Encounter`, `Procedure`, `RelatedPerson`); FHIR R4 (`MedicationStatement`, `Consent`); X12 270/271 eligibility re-check at time of service |
| **I4 — Closing the Loop** | Da Vinci CDex (post-treatment push, same mechanism as I1's referral, reversed), **SMART Imaging Access** (Dr. Parker retrieves the post-operative DICOM image), ARex (image copy, the fallback), Subscriptions Backport (Linda's message), ODE (under development) |
| **I5 — Billing Two Practices** | X12 837D / 835 (the real wire transactions in this use case, because the narrative bills DentaQuest by 837D); US Core `Procedure` data supporting the claims |
| **I6 — Patient Access** | CARIN Blue Button 2.2.0 (the payer's Patient Access API: the financial `C4BB-ExplanationOfBenefit-Oral` profile, with `C4BB-Patient` and `C4BB-Coverage`); **SMART Imaging Access** (the app retrieves the DICOM images from each practice); SMART App Launch (standalone launch for the patient app); US Core 6.1.0 |

**Not in scope:** pre-referral Plan-Net provider search and HL7 v2 messaging (see §6).

**Draft-IG caveat:** ARex and SMART Imaging Access are both draft specifications. A conformance failure on either is a finding about the draft, not necessarily a defect in a participant's system.

---

## 2. Step-by-Step by Stakeholder

### 2a. Payer — DentaQuest (relevant to I1, I2, I3, I5, I6)

1. **I1:** Expose a FHIR endpoint that accepts a CDex provider-to-payer `Communication` referencing the referral `ServiceRequest`. Store it and make it retrievable later by referral identifier, so it can be associated with the PA request and the claims.
2. **I2:** Expose a CDS Hooks `order-sign` service that evaluates an order for D3320, D2950, and D2740 together and returns a card indicating PA is required.
3. **Provider Access (I2, before the request is submitted):** hold an attribution list (`Group`, `pdex-provider-group`) for the receiving practice that includes the member from the day the I1 referral notice arrived, and serve that member's `Patient`, `Coverage` and claims history to that practice. Claims are `C4BB-ExplanationOfBenefit-Oral-Basis|2.2.0`: **no amounts**. Return nothing for a practice whose list does not hold the member. The standard operation is `Group/[id]/$davinci-data-export`; read and search are enough for this event.
4. Serve the DTR `Questionnaire` that states the documentation requirement: clinical notes documenting medical necessity, and images.
5. Accept the PAS `Claim` (`use: preauthorization`) with three service lines. When the `Claim` references an ARex manifest, retrieve each content object and **verify its digest** before relying on it.
6. Return a `ClaimResponse` — `outcome: complete`, `disposition: Approved`, `preAuthRef` populated, and a validity period of 180 days from approval. DentaQuest's published Texas standard is 3 business days (expedited: 1). In UC07 the approval comes 3 business days after submission.
7. Confirm your `ClaimResponse` carries the standard caveat that authorization is not a payment guarantee — a named test consideration in this project, not a defect.
8. **I5:** Accept both 837Ds (route by clearinghouse Payer ID `CX014`), match the restorative claim's PA reference to the `ClaimResponse`, adjudicate, and return a 835 for each. DentaQuest is a payer and carries **no NPI**.
9. **I3:** Answer the 270 eligibility inquiry: active coverage, benefits used, authorization on file.
10. **I6:** Serve the member's `Patient`, `Coverage` and both paid claims to the patient app, with amounts.

### 2b. Referring Practice — Dr. Parker's pediatric practice (relevant to I1, I4, I5, I6)

1. Load the registry and base tiers first (see §4).
2. At I1, record the evaluation, findings, and diagnoses; produce the periapical and bitewing `ImagingStudy` resources, each with an `endpoint` pointing at your DICOMweb service. Serve the DICOM files in [`interaction-01/dicom/`](../fhir-resources/purpose-built/uc07-pediatric-rootcanal/interactions/interaction-01/dicom/).
3. Send the referral to Dr. Garcia by CDex push — `ServiceRequest` (priority routine), clinical notes, treatment plan, `Condition`, and `ImagingStudy` pointers. **Do not embed the images in the push.** Dr. Garcia retrieves them.
4. Within the same window, send the structured referral notification to DentaQuest (`Communication` referencing the `ServiceRequest`).
5. Let Dr. Garcia's system search your `ImagingStudy` records and retrieve the images with a SMART token (`system/ImagingStudy.rs`). See §6b. Log each retrieval as an `AuditEvent`.
6. At I4, receive the post-treatment push. Distinguish the clinical items (`ClinicalImpression`, `ImagingStudy`, `DocumentReference`) from the courtesy `Communication`, file each appropriately, retrieve the post-operative DICOM image from Dr. Garcia's server, and set the referral to `completed`.
7. At I5, submit an 837D for D0140, D0220 (tooth #4) and D0270.
8. At I6, let Linda's app retrieve Joe's `ImagingStudy` records and images (`patient/ImagingStudy.rs`).

### 2c. Receiving Practice — Dr. Garcia's restorative practice (relevant to I1–I6)

1. **I1:** Receive the referral and its `Task`. Get a SMART token from Dr. Parker's server, retrieve the two DICOM images by the UIDs in their `ImagingStudy` records (§6b), and show them. If the DICOM server cannot be reached, retrieve the ARex copies.
2. **I2:** At treatment-plan order entry, fire CRD and handle the returned card. Before submitting, read DentaQuest's Provider Access API for Joe: find your attribution list by your practice NPI (`Group?identifier=http://hl7.org/fhir/sid/us-npi|2900000185`), find the member by the Medicaid beneficiary ID on the referral's `Coverage` (not the payer's online member ID, which is for patient apps), then read `Coverage` and `ExplanationOfBenefit`. Expect two history claims with no amounts and no prior authorization. Match what the plan returns to your own records with `interaction-02/provider-access/crosswalk.json`. The July 8 visit is not there yet. Then launch DTR and submit the completed `QuestionnaireResponse`. Publish the notes and images as an ARex manifest (with signed `Provenance`) and submit the PAS `Claim` referencing it. Close the DTR `Task` on approval. Create the `Appointment` and set the referral `Task` to `appointment-booked`: that sends Linda's message.
3. **I3:** Run a 270/271 eligibility check at time of service. Review medications for surgical risk. Obtain guardian consent as a `Consent` naming Linda Castle's `RelatedPerson` as the consenting actor and referencing the authorized procedures. Record `Procedure` for D3320, D2950, and D2740, each on tooth #4 and each traceable to the PA.
4. **I4:** Push the post-treatment package to Dr. Parker by CDex — `ClinicalImpression` (treatment and healing status), the post-op `ImagingStudy` (your DICOMweb endpoint; serve the file in [`interaction-04/dicom/`](../fhir-resources/purpose-built/uc07-pediatric-rootcanal/interactions/interaction-04/dicom/)), a `DocumentReference` clinical note, and a separate thank-you `Communication`. Include a `CarePlan` for follow-up. The package carries the `Task` as `completed`, `outcome-final`. Once Dr. Parker's practice has accepted it, set the same on your own server: that sends Linda's message. Return the referral `ServiceRequest` as you received it; Dr. Parker's practice completes it.
5. **I5:** Submit an 837D for D3320, D2950, and D2740, **with the `preAuthRef` from the `ClaimResponse` on the claim**.
6. **I6:** Let Linda's app retrieve the post-operative `ImagingStudy` and image (`patient/ImagingStudy.rs`).

### 2d. Patient-Facing App (relevant to I1, I2, I4, I6)

1. **I1, I2, I4:** Create Linda's subscription and show one message at each status in §5.
2. **I6, find the member with the payer's online member ID**, the identifier DentaQuest issued for online access: `Patient?identifier=https://dentaquest.example.org/fhir/online-id|DQ-ONLINE-TX-0038211` (synthetic). No provider system holds this ID. Do not search by a practice's medical record number.
3. **Read the member's `Coverage` and `ExplanationOfBenefit`** from the payer's Patient Access API. Expect two oral EOBs on `C4BB-ExplanationOfBenefit-Oral|2.2.0`: the pediatric evaluation (2026-07-08) and the restorative treatment (2026-07-22).
4. **Show each claim line** (CDT code, tooth, date), the **submitted amount, the benefit amount and the member liability** (Medicaid: zero), and the **prior authorization number** on the restorative claim. Each EOB carries a `processNote` that says the amounts are synthetic.
5. **Retrieve Joe's three radiographs** from the practices, with Linda's sign-in at each practice (§6b), and show them.
6. **Match the payer's data to the practices' data** with [`crosswalk.json`](../fhir-resources/purpose-built/uc07-pediatric-rootcanal/interactions/interaction-06/crosswalk.json): for every payer-side resource and claim line, the provider-side resource and the business key. Never match on FHIR ids.
7. **Linda acts for a minor.** Assumption: DentaQuest and both practices have given her proxy access.

---

## 3. Stub Specifications

| Role | Minimum bar |
|---|---|
| **Payer stub (DentaQuest)** | Accept and store a `Communication` notification; serve the Provider Access fixtures (attribution `Group`, member, coverage, two non-financial claims) read-only to the receiving practice; return a fixed "PA required" CDS card for the D3320 + D2950 + D2740 order; serve a static `Questionnaire`; accept a `Claim` with an ARex manifest reference (retrieving at least one object and checking its digest); return a fixed-approved `ClaimResponse` with a PA number and a 180-day period; accept two 837Ds and match the PA reference on the restorative claim; serve the member, coverage and two paid claims to the patient app |
| **Referring practice stub** | Send a `ServiceRequest` with its `ImagingStudy` records and a diagnosis; send the payer notification; serve the DICOM files over WADO-RS (an Orthanc instance is sufficient); accept a post-treatment push and correctly separate the thank-you `Communication` from clinical content |
| **Receiving practice stub** | Accept a referral and retrieve one DICOM image by WADO-RS; read the plan's Provider Access data for the member and show the two history claims without amounts; return a fixed CRD/DTR sequence; produce an ARex manifest for at least one object; record three `Procedure` resources and one `Consent` naming a `RelatedPerson`; push a fixed post-treatment package |
| **Patient app stub** | Show the three messages; find the member by online member ID; read `Coverage` and the two oral EOBs; display each line with its amounts and member liability; show the prior authorization number and one radiograph; optionally match the payer's data to provider-side data using `crosswalk.json` |

---

## 4. Resource Index

Logical IDs match the files in [`uc07-pediatric-rootcanal/`](../fhir-resources/purpose-built/uc07-pediatric-rootcanal/) and [`durable/`](../fhir-resources/durable/). The [data README](../fhir-resources/purpose-built/uc07-pediatric-rootcanal/README.md) lists every value that is an assumption.

### Registry (durable) — load first; reusable across use cases

| Logical ID | Type | Purpose |
|---|---|---|
| `org-pediatric-dental-tx`, `org-restorative-dental-tx` | Organization | The two practices (fictional) |
| `org-dentaquest-tx` | Organization | DentaQuest, type `pay`, Payer ID `CX014`, no NPI |
| `loc-pediatric-dental-tx`, `loc-restorative-dental-tx` | Location | Office locations (POS 11) |
| `pract-mary-parker`, `pract-max-garcia` | Practitioner | Synthetic, Luhn-valid NPIs |
| `endpoint-pediatric-fhir`, `endpoint-restorative-fhir`, `endpoint-dentaquest-tx` | Endpoint | One FHIR endpoint per organization |
| `endpoint-pediatric-dicomweb`, `endpoint-restorative-dicomweb` | Endpoint | Each practice's DICOMweb (WADO-RS) address |
| `endpoint-dentaquest-tx-provider-access` | Endpoint | DentaQuest's Provider Access API, a separate address from its general FHIR endpoint |
| `plandef-dentaquest-d3320-d2950-d2740-pa-rule`, `lib-dentaquest-d3320-d2950-d2740-pa-logic`, `questionnaire-dentaquest-d3320-d2950-d2740-pa-dtr` | PlanDefinition / Library (stub) / Questionnaire | DentaQuest's prior-authorization rule for the bundled plan (synthetic policy) |
| `cds-hooks-discovery-dentaquest.json` (service `dentaquest-d3320-d2950-d2740-pa-check`) | (non-FHIR) | CDS Hooks discovery for the CRD `order-sign` call |

### Base — load second; UC07-specific

| Logical ID | Type | Purpose |
|---|---|---|
| `patient-joe-castle` | Patient | Joe Castle |
| `relatedperson-linda-castle` | RelatedPerson | Mother and guardian |
| `coverage-joe-castle-dentaquest` | Coverage | DentaQuest Texas Medicaid dental plan |
| `practrole-mary-parker`, `practrole-max-garcia` | PractitionerRole | Each clinician at their practice |
| `subscription-linda-uc07-milestones` | Subscription | Linda's app follows the referral `Task`. In no Bundle: load it by itself |

### Interaction 1 — The Handoff (2026-07-08)

`encounter-eval`; `condition-caries-tooth4`, `condition-periapical-abscess-tooth4`; `observation-mob-decay`, `observation-periapical-radiolucency`; `imagingstudy-periapical`, `imagingstudy-bitewing`; `diagnosticreport-periapical`, `diagnosticreport-bitewing` (CDT-coded, not LOINC — see §7); `documentref-clinical-notes`, `documentref-treatment-plan`; `procedure-d0140`, `procedure-d0220`, `procedure-d0270`; `servicerequest-referral`; `communication-payer-notification`; `task-referral`; `provenance-referral`; `arex-manifest-radiographs` with `arex-entry-periapical`, `arex-entry-bitewing` and `arex-provenance-radiographs`; the DICOM files `dicom/radiograph-periapical.dcm` and `dicom/radiograph-bitewing.dcm`. Files: [`interaction-01/`](../fhir-resources/purpose-built/uc07-pediatric-rootcanal/interactions/interaction-01/).

### Interaction 2 — Three Procedures, One Authorization (2026-07-09 – 07-15)

`questionnaireresponse-dentaquest-pa`; `task-dtr`; `claim-pa-request`; `arex-manifest-pa-docs` (a `List`), three ARex content entries (`arex-entry-pa-periapical`, `arex-entry-pa-bitewing`, `arex-entry-pa-narrative`; the `-pa-` ids differ from I1's entries, which are different resources), `arex-provenance-pa-docs`; `claimresponse-pa-approval` (PA `TX-DQ-PA-2026-061204`, valid 2026-07-15 to 2027-01-11); `appointment-consultation`; `task-referral` (same id as I1, new version). Files: [`interaction-02/`](../fhir-resources/purpose-built/uc07-pediatric-rootcanal/interactions/interaction-02/).

**Provider Access (the payer's view, read by the receiving practice before it submits)**, in [`interaction-02/provider-access/`](../fhir-resources/purpose-built/uc07-pediatric-rootcanal/interactions/interaction-02/provider-access/), kept apart from the practice's own I2 resources and not in `interaction-02-bundle.json`: `group-restorative-dental-tx-attribution-payer` (PDex Provider Group: Joe attributed to Dr. Garcia's practice from 2026-07-08); the plan's member, coverage, practices and dentists (`patient-joe-castle-payer`, `coverage-joe-castle-dentaquest-payer`, `org-dentaquest-tx-payer`, `org-pediatric-dental-tx-payer`, `org-restorative-dental-tx-payer`, `pract-mary-parker-payer`, `pract-max-garcia-payer`: the **same ids as Interaction 6**, as they stood on 2026-07-09); and two non-financial history claims, `eob-recall-visit-2025-07-c4bb-basis` (D0120, D1110, D0274, D1206) and `eob-recall-visit-2026-01-c4bb-basis` (D0120, D1110, D1206). Also `provider-access-bundle.json`, `crosswalk.json` and `check_provider_access.py`. **The two visits are invented history (owner-approved 2026-11-30).**

**Medical history and medications (added to Interaction 1 on 2026-11-30, owner-supplied):** `condition-asthma`, `medicationstatement-fluticasone`, `medicationstatement-montelukast`, `medicationstatement-albuterol`, in `interaction-01/`, referenced from `servicerequest-referral.supportingInfo` and carried in every cumulative Bundle. Dr. Garcia reviews them at the consultation.

### Interaction 3 — Linda Says Yes (2026-07-22)

`encounter-consult`; `consent-joe-castle-treatment`; `coverageeligibilityrequest-consult`, `coverageeligibilityresponse-consult` (the 270/271 result in FHIR, with synthetic benefit amounts and limits). Files: [`interaction-03/`](../fhir-resources/purpose-built/uc07-pediatric-rootcanal/interactions/interaction-03/). `encounter-treatment` and the three procedures are in `interaction-04/`; `interaction-03-bundle.json` includes them. The medications Dr. Garcia reviews are the three `MedicationStatement`s of Interaction 1.

### Interaction 4 — Closing the Loop (2026-07-22)

`encounter-treatment`; `procedure-d3320`, `procedure-d2950`, `procedure-d2740`; `clinicalimpression-posttx-summary`; `careplan-posttx`; `imagingstudy-postop` with `dicom/radiograph-postop.dcm`; `arex-manifest-postop`, `arex-entry-postop-periapical`, `arex-provenance-postop`; `documentref-postop-clinical-note`; `communication-thank-you`; `servicerequest-referral` (as received, `active`); `task-referral` (same id, new version, `completed`, `outcome-final`). Files: [`interaction-04/`](../fhir-resources/purpose-built/uc07-pediatric-rootcanal/interactions/interaction-04/). `interaction-04-bundle.json` holds no Interaction 3 files.

### Interaction 5 — Billing Two Practices (2026-07-23)

`eob-pediatric-claims-sharing` (D0140, D0220, D0270; 130 USD), `eob-restorative-claims-sharing` (D3320, D2950, D2740; 2,260 USD; the prior authorization number). Files: [`interaction-05/`](../fhir-resources/purpose-built/uc07-pediatric-rootcanal/interactions/interaction-05/). The charges are made up and match the Interaction 6 EOBs. `servicerequest-referral` is `completed` in `interaction-05-bundle.json`: Dr. Parker has closed it. The 837D and 835 are X12 and are not in the test data.

### Interaction 6 — Patient Access (2026-07-28)

DentaQuest's own record of Joe, on **CARIN Blue Button 2.2.0** profiles. Files: [`interaction-06/`](../fhir-resources/purpose-built/uc07-pediatric-rootcanal/interactions/interaction-06/). `patient-joe-castle-payer` (with the online member ID), `coverage-joe-castle-dentaquest-payer`, `org-dentaquest-tx-payer`, `org-pediatric-dental-tx-payer`, `org-restorative-dental-tx-payer`, `pract-mary-parker-payer`, `pract-max-garcia-payer`, and two EOBs with amounts: `eob-pediatric-evaluation-c4bb` (file `eob-pediatric-evaluation-c4bb-oral.json`) and `eob-restorative-treatment-c4bb` (file `eob-restorative-treatment-c4bb-oral.json`). Also `interaction-06-bundle.json`, `crosswalk.json` and `check_interaction_06.py`. The amounts are synthetic. The radiographs are the `ImagingStudy` records of Interactions 1 and 4, on the practices' servers.

---

## 5. Patient-Facing App

1. Create the subscription [`subscription-linda-uc07-milestones.json`](../fhir-resources/purpose-built/uc07-pediatric-rootcanal/base/subscriptions/subscription-linda-uc07-milestones.json) before Interaction 1, on **Dr. Garcia's server**. That practice receives the referral `Task` and updates it, so all three messages come from there.
2. Show one message at each status below. The app writes the text.
3. In Interaction 6, read the claims from DentaQuest and the radiographs from the practices (§2d).

| Date | Message | Trigger |
|---|---|---|
| 07-08 | "Joe's referral was sent to Dr. Garcia." | `Task` `referral-sent` |
| 07-15 | "Joe's treatment is approved. Appointment July 22 at 9:30." | `Task` `appointment-booked` |
| 07-22 | "Joe's treatment is complete. Dr. Parker has the report." | `Task` `outcome-final` |

No message for the notice to DentaQuest, the plan's requirements, the request, the approval alone, or the claims.

---

## 6. Tooling — what you need to actually run this

UC07 is **FHIR plus DICOMweb and X12**. There is no HL7 v2 artifact in this use case, so no MLLP transport or interface engine is needed.

### 6a. FHIR services

- **A FHIR R4 server** (HAPI FHIR or OnyxOS; any R4-conformant server works). Load by `PUT [base]/{ResourceType}/{id}` in the order Registry → Base → Interaction.
- **Profile validation:** the HL7 FHIR Validator CLI against the declared profiles and the exact IG package versions in use. Run it before the Connectathon if strict conformance will be checked.
- **CRD / DTR / PAS (I2):** CDS Hooks is an HTTP `POST` with a defined JSON shape; DTR serves a `Questionnaire`; PAS exchanges `Claim` and `ClaimResponse`.

### 6b. Imaging — DICOM between practices, and to Linda's app (I1, I4, I6)

The system that needs the image retrieves it. In I1 Dr. Garcia retrieves from Dr. Parker; in I4 the direction reverses; in I6 Linda's app retrieves from both. **SMART Imaging Access** ([Argonaut, draft 0.1.0](https://build.fhir.org/ig/argonautproject/smart-imaging/)) is the main route.

1. **Discover:** read `{FHIR base}/.well-known/smart-configuration`; look for the capability `smart-imaging-access`.
2. **Get a token:** practice to practice with SMART Backend Services, `system/ImagingStudy.rs`. Linda's app with SMART App Launch, `patient/ImagingStudy.rs`.
3. **Find the study:** search `ImagingStudy` for the patient, or use the records in the referral. The record holds the study, series and instance UIDs and the DICOMweb `Endpoint`. It holds no pixels.
4. **Retrieve by WADO-RS**, with the same token: `{Endpoint.address}/studies/{study UID}/series/{series UID}/instances/{instance UID}`, `Accept: multipart/related; type="application/dicom"; transfer-syntax=*`.
5. **Show the image** and check that patient and UIDs match the `ImagingStudy`.

| File | `ImagingStudy` | Served by |
|---|---|---|
| [`radiograph-periapical.dcm`](../fhir-resources/purpose-built/uc07-pediatric-rootcanal/interactions/interaction-01/dicom/radiograph-periapical.dcm) | `imagingstudy-periapical` | Pediatric practice |
| [`radiograph-bitewing.dcm`](../fhir-resources/purpose-built/uc07-pediatric-rootcanal/interactions/interaction-01/dicom/radiograph-bitewing.dcm) | `imagingstudy-bitewing` | Pediatric practice |
| [`radiograph-postop.dcm`](../fhir-resources/purpose-built/uc07-pediatric-rootcanal/interactions/interaction-04/dicom/radiograph-postop.dcm) | `imagingstudy-postop` | Restorative practice |

- The radiographs are sample images marked "SAMPLE", not Joe's. They do not show tooth #4 or the diagnosis, and the "bitewing" is a periapical radiograph.
- **To serve them:** load the files into a PACS or DICOMweb server (for example Orthanc or dcm4chee) behind a SMART server. Replace the synthetic `Endpoint.address` with your own.
- **Fallback:** if the DICOM server cannot be reached, retrieve the ARex copy (§6c). `ImagingStudy.identifier` repeats the referral identifier that the manifest carries. This link is a local convention, not an ARex rule.
- **Not covered by SMART Imaging Access:** import into the receiver's own archive, and how the practices come to trust each other.
- **The OHIA test server has no DICOMweb service yet**, so this step cannot be tested on it (§8).

**Optional, a proposal: sharing by link.** Linda can give another dentist a SMART Health Link that holds Joe's DICOM images ([`shlink-dicom`](https://github.com/jmandel/shlink-dicom), draft, not part of an HL7 guide). A link holds the key to the images: never put a real one in a repository or a message to a group.

### 6c. Attachments — ARex (I2; fallback in I1 and I4)

Publish the supporting notes and images as signed, individually retrievable objects, with a digest per object and a time-limited grant scoped to the manifest. The payer retrieves each object and verifies it. Exercise at least one failure case: digest mismatch, expired grant, or unreachable manifest.

### 6d. Claims and eligibility (I3, I5)

270/271 and 837D/835 are X12 and need an X12 translator or clearinghouse stub. Route DentaQuest claims by Payer ID `CX014`.

---

## 7. What to do if something doesn't match

Check this guide's Resource Index and the interaction write-ups first. If a resource doesn't match what your system expects, it's either a documented design decision or genuinely new — flag it rather than silently working around it. Known decisions and open items:

- **No LOINC on radiograph reports.** LOINC is not used in US dentistry; `DiagnosticReport` is coded with CDT (D0220, D0270). This is a documented FHIR/US Core gap for dental, not an oversight.
- **Payers carry no NPI.** DentaQuest is `Organization.type: pay` with Payer ID `CX014` and no `us-npi` identifier.
- **Two Tasks.** `task-referral` is the one coordination `Task`. `task-dtr` is DentaQuest's documentation requirement and closes on approval.
- **Guardian coding.** `RelatedPerson.relationship` carries `MTH` and `GUARD` (v3-RoleCode).
- **No diagnosis codes from the dentists.** Dental findings and diagnoses are text. Asthma keeps its ICD-10-CM code.
- **Bundled PA.** The narrative treats root canal, build-up, and crown as one three-line authorization. **Open:** whether DentaQuest requires one request for each procedure. Its actual rule for these CDT codes is not confirmed; check the TX HHSC Provider Office Reference Manual and Authorization Catalog.
- **ARex** is a draft. ARex has been accepted by FAST, HL7's FHIR at Scale Taskforce, to become an HL7 specification, and OHIA adopts it on that assumption. The manifest is a `List` with `DocumentReference` content entries (verified against ARex v0.2.0). The Provenance signature is left to test time, and the digests are real, over the sample files.
- **Known PAS errors, kept on purpose.** The PAS `Claim` profile requires `item.productOrService` from a value set without CDT codes, so HL7's validator reports an error on each of the three lines. `Claim.supportingInfo` can not point at an ARex `List` in its standard slice, so a local category is used. Both are feedback for the PAS authors.
- **HL7's validator** checks the FHIR files on every pull request. The accepted errors and their reasons are in [`accepted.json`](../validation/accepted.json).
- **CDT display text.** CDT code descriptors are ADA-copyrighted; confirm what display text may be published in this public repository.

---

## 8. The OHIA Test Server

Synthetic data only. The organizer gives you the address and the token.

### 8.1 Who plays what

| Interaction | You play | The server plays | Can be tested today |
|---|---|---|---|
| **I1 — referral** | Referring practice | Receiving practice | Yes |
| **I1 — referral** | Receiving practice | Referring practice | Yes. The organizer sends you the referral |
| **I1 — notice to the payer** | Referring practice | DentaQuest | Yes |
| **I1, I4, I6 — radiographs as DICOM** | The system that retrieves | The practice that took the image | **No.** The server has no DICOMweb service yet. Test with a partner |
| **I1 — radiographs by ARex (fallback)** | Receiving practice | Referring practice | Yes |
| **I2 — Provider Access** | Receiving practice | DentaQuest | Yes: read and search. No bulk export |
| **I2 — CRD, DTR, PAS** | Receiving practice | DentaQuest | Yes. It approves every well-formed request |
| **I3** | — | — | No |
| **I4 — closed loop** | Receiving practice | Referring practice | In part. It stores and checks the package. It always answers as Dr. Garcia's practice, so expect a finding that the ARex manifest is meant for another organization. It does not close the referral |
| **I5 — X12 claims** | — | — | No |
| **I6 — claims** | Patient app | DentaQuest | Yes, with the shared token. No SMART App Launch |
| **Linda's messages** | Patient app | — | No. Test with a partner |

What is deployed can be older than what is built: ask the organizer. Routes and errors: [API reference](https://github.com/lp-digitalhealth/ohia-fhir-test-server/blob/main/docs/using-the-reference-server/API_REFERENCE.md). ARex: [retrieval guide](https://github.com/lp-digitalhealth/ohia-fhir-test-server/blob/main/docs/using-the-reference-server/AREX_RETRIEVAL_GUIDE.md).

### 8.2 What to send, and what success looks like

| Interaction | You do | Success |
|---|---|---|
| I1 — referral | `POST /ode/receive/uc07` with the referral as a transaction Bundle. Do not embed images | Each entry created; the receipt is `complete`; the ARex copies are saved |
| I1 — notice | Include the `Communication` in the same Bundle. Referral and notice use one endpoint (owner's decision) | The notice is listed under the referral identifier |
| I2 | Call `order-sign` with the three-procedure order; read the plan's record, with the header `X-Requesting-Provider-NPI: 2900000185`; read the `Questionnaire`; publish the ARex manifest; submit the PAS `Claim` | "Prior authorization required", then an approval with a number and 180 days of validity |
| I4 | Send the post-treatment package, with the `Task` as `completed`, to `POST /ode/receive/uc07` | The package is stored under the same referral |
| I6 | Find Joe by the online member ID; read `Coverage` and `ExplanationOfBenefit` | Two EOBs, with amounts, $0 owed and the authorization number |

### 8.3 How a Claim or an `ImagingStudy` points at its ARex manifest

Local conventions, not ARex or PAS rules:

- `Claim.identifier` repeats the manifest's business identifier, and `Claim.supportingInfo` also references the manifest `List`, under a local category.
- `ImagingStudy.identifier` repeats the manifest's business identifier. In I1 and I4 that is the referral identifier, so a search for it returns both manifests.

### 8.4 Checks on what you send

The checks are structural. The server does not validate against a FHIR profile, so a pass is not a conformance result. A finding does not reject the submission.

### 8.5 The patient's view of the prior authorization (optional)

Under CMS-0057 the payer's Patient Access API must let the patient see their prior authorizations. This can be added next to the two EOBs of Interaction 6, with the PDex Prior Authorization profile (`ExplanationOfBenefit`, `use: preauthorization`). It has no test data and is not on the server.

### 8.6 Open items

| Item | Owner |
|---|---|
| DICOMweb service with SMART authorization on the test server | Test server team, planned |
| SMART App Launch for the patient app | Test server team, January 2027 |
| How DentaQuest and the practices record that Linda acts for Joe | Owner |
| The PAS profile excludes CDT codes and has no place for an ARex manifest | Owner, to raise with the PAS authors |
| Amounts in Interactions 3, 5 and 6 are synthetic | Owner, to confirm or replace |
| Clinical review | Both experts |
