# UC07-I1: The Handoff

**Corresponds to:** 2026-07-08, 09:30 through 10:30.

**Setting:** Pediatric dental practice → restorative dental practice; pediatric dental practice → DentaQuest

## What happens

Joe Castle, 16, comes to Dr. Mary Parker, his pediatric dentist, with pain when chewing on the upper right. Dr. Parker performs a limited oral evaluation and takes a periapical and a bitewing radiograph. Findings: decay that has reached the pulp and a periapical infection on tooth #4, the maxillary right second premolar. The tooth is restorable. Plan: root canal therapy, a build-up and a crown. Joe has asthma and takes fluticasone and montelukast as daily controllers, and an albuterol rescue inhaler.

At 10:15 Dr. Parker refers Joe to Dr. Max Garcia, a general dentist. The referral holds the diagnoses, clinical notes, proposed treatment plan, medical history, medications, coverage, and where to retrieve the radiographs.

At 10:16 Dr. Parker's practice notifies DentaQuest that Joe was referred.

By 10:30 Dr. Garcia has retrieved both radiographs from Dr. Parker's imaging server, as the original DICOM images, and reviewed them with the referral.

## What Linda Sees (patient-facing)

📱 *"Joe's referral was sent to Dr. Garcia."*

## Key resources exchanged in this interaction

| Resource | Content |
|---|---|
| `ServiceRequest` | Referral `REF-2026-UC07-001`, routine |
| `Task` | `in-progress`, `referral-sent` |
| `Condition` | Caries penetrating into the pulp; periapical abscess without sinus; asthma (`J45.909`) |
| `Observation`, `DiagnosticReport` | MOB decay, periapical radiolucency; one report for each radiograph |
| `ImagingStudy`, `Endpoint` | Periapical and bitewing: DICOM identifiers and the imaging server's address |
| `List` (ARex manifest) | Copies of both radiographs, the fallback |
| `DocumentReference` | Clinical notes, proposed treatment plan |
| `MedicationStatement` | Fluticasone, montelukast, albuterol |
| `Communication` | Notice to DentaQuest |

## Why this matters for testing

1. Dr. Garcia's system finds the `ImagingStudy`, gets a SMART access token and retrieves the DICOM images. No disk, portal or second login.
2. The images match the `ImagingStudy`: same patient, study, series and instance.
3. If the DICOM server cannot be reached, the ARex copies arrive.
4. DentaQuest can later match the notice to the prior authorization request and the claims, by the referral identifier.
5. Linda's message is sent once, when the `Task` reaches `referral-sent`.

## What's deliberately NOT part of this interaction

- Coverage requirements and prior authorization (Interaction 2).
- Images inside the referral.
- Import of the images into Dr. Garcia's own archive. SMART Imaging Access does not cover it.
