# UC07-I6: Patient Access

**Corresponds to:** 2026-07-28, evening.

**Setting:** DentaQuest → patient app; pediatric and restorative dental practices → patient app

## What happens

Linda opens the patient app on her phone and signs in to DentaQuest for Joe. The app shows:

1. Joe's coverage: Texas Medicaid dental through DentaQuest, active through 2026-12-31.
2. Dr. Parker's claim, 2026-07-08: limited oral evaluation, periapical radiograph of tooth #4, bitewing radiograph.
3. Dr. Garcia's claim, 2026-07-22: root canal therapy, build-up and crown, tooth #4. Authorization `TX-DQ-PA-2026-061204`.

| Claim (USD) | Charged | Plan's benefit | Discount | Paid | Linda owes |
|---|---:|---:|---:|---:|---:|
| Dr. Parker | 130 | 88 | 42 | 88 | 0 |
| Dr. Garcia | 2,260 | 1,530 | 730 | 1,530 | 0 |

Linda then signs in to each practice. The app retrieves the periapical and bitewing radiographs from Dr. Parker's imaging server and the post-operative radiograph from Dr. Garcia's.

## What Linda Sees (patient-facing)

Both claims, $0 owed, and Joe's three radiographs. She can save the radiographs and share them.

## Key resources exchanged in this interaction

| Resource | Content |
|---|---|
| `Patient`, `Coverage` | DentaQuest's record of Joe, found by his online member ID |
| `ExplanationOfBenefit` | Two paid dental claims, with amounts (CARIN Blue Button Oral, 2.2.0) |
| `ImagingStudy`, `Endpoint` | Three studies, from the practices' records in Interactions 1 and 4 |

## Why this matters for testing

1. The app finds Joe at DentaQuest by the online member ID, not by a practice's record number.
2. The app matches DentaQuest's record to the practices' records by business identifiers, never by FHIR id. `crosswalk.json` lists each match.
3. The app retrieves DICOM images with Linda's own SMART sign-in (`patient/ImagingStudy.rs`), and shows them.
4. The authorization number from Interaction 2 is on Dr. Garcia's claim.
5. Joe is a minor and Linda acts for him. **Assumption:** DentaQuest and both practices have given her proxy access. No FHIR record holds it.

**Optional, a proposal:** Linda shares the radiographs with another dentist by a SMART Health Link that holds DICOM images ([`shlink-dicom`](https://github.com/jmandel/shlink-dicom), draft). It is not part of an HL7 guide.

## What's deliberately NOT part of this interaction

- Radiographs from DentaQuest. They come from the practices.
- Provider Access (Interaction 2) and payer-to-payer exchange.
- DentaQuest's view of the prior authorization. Optional: see the [companion guide](../../../companion-guides/UC07-companion-guide.md#85-the-patients-view-of-the-prior-authorization-optional).
- Pending, partly paid and denied claims.
- X12 messages (Interaction 5).
