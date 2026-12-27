# UC07 Interactions

| Interaction | Dates | Exchange | FHIR files |
|---|---|---|---|
| [UC07-I1: The Handoff](uc07-i1-the-handoff.md) | 2026-07-08 | Pediatric practice → restorative practice; pediatric practice → DentaQuest | built |
| [UC07-I2: Three Procedures, One Authorization](uc07-i2-three-procedures-one-authorization.md) | 2026-07-09 to 07-15 | Restorative practice ↔ DentaQuest | built |
| [UC07-I3: Linda Says Yes](uc07-i3-linda-says-yes.md) | 2026-07-22 | Restorative practice ↔ DentaQuest (eligibility) | built |
| [UC07-I4: Closing the Loop](uc07-i4-closing-the-loop.md) | 2026-07-22 | Restorative practice → pediatric practice | built |
| [UC07-I5: Billing Two Practices](uc07-i5-billing-two-practices.md) | 2026-07-23 | Both practices → DentaQuest | built |
| [UC07-I6: Patient Access](uc07-i6-patient-access.md) | 2026-07-28 | DentaQuest and both practices → patient app | built |

See also: [use case](../UC07-Texas-Medicaid-Pediatric-RootCanal.md), [companion guide](../../../companion-guides/UC07-companion-guide.md), [readiness checklist](../../../companion-guides/UC07-readiness-checklist.md), [FHIR data](../../../fhir-resources/purpose-built/uc07-pediatric-rootcanal/README.md).

## What Linda sees

Linda Castle is Joe's mother and guardian. Joe is 16. **Assumption:** both practices and DentaQuest have given her proxy access. Her app follows the referral `Task` on Dr. Garcia's server; the practice that receives the referral keeps the `Task` up to date.

| Interaction | What Linda sees |
|---|---|
| I1 | "Joe's referral was sent to Dr. Garcia." |
| I2 | "Joe's treatment is approved. Appointment July 22 at 9:30." |
| I3 | At the visit: Dr. Garcia explains the risks and benefits, and she consents |
| I4 | "Joe's treatment is complete. Dr. Parker has the report." |
| I5 | No message |
| I6 | Both claims, $0 owed, and Joe's radiographs |

## Radiographs

| Between | How |
|---|---|
| The two dentists (I1, I4) | The receiving practice retrieves the DICOM image from the practice that took it, by **SMART Imaging Access**. An **ARex** copy is the fallback |
| Restorative practice and DentaQuest (I2) | **ARex** copies, with the prior authorization request |
| Linda's app (I6) | The app retrieves the DICOM images from each practice, by **SMART Imaging Access** |

The radiographs are sample images marked "SAMPLE", not Joe's. They do not show tooth #4 or the diagnosis, and the "bitewing" is a periapical radiograph.

SMART Imaging Access (0.1.0) and ARex (0.2.0) are drafts. ARex has been accepted by FAST, HL7's FHIR at Scale Taskforce, to become an HL7 specification, and OHIA adopts it on that assumption.

## The FHIR data

- **Load** `durable/`, then `base/`, then one interaction. Or load one Bundle: each holds everything it needs. Bundles I1 to I5 include the earlier interactions, except that Bundle I4 leaves out the Interaction 3 files. Bundle I6 is DentaQuest's own record and stands alone.
- **Load with `PUT`**, into an empty server or a separate partition. UC04a uses some of the same ids.
- **Not in the Bundles:** the CRD, DTR and PAS services, the DICOMweb and ARex image servers, the X12 clearinghouse, and Linda's subscription.
- **DentaQuest** is `org-dentaquest-tx`, separate from UC02a's `org-dentaquest`.
- **ARex digests** are real, over the files in the `arex-payloads/` folders. The signature on each ARex `Provenance` is a placeholder; make a real one at test time.
- **Values that are not in the use case** are listed as assumptions in the [data README](../../../fhir-resources/purpose-built/uc07-pediatric-rootcanal/README.md).
- **CDT display text** is ADA copyright. Confirm what may be published here.
- **Open question:** whether DentaQuest takes one request with three lines, as this use case does, or one request for each procedure.
