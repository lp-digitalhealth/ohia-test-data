# UC07-I4: Closing the Loop

**Corresponds to:** 2026-07-22, 13:30 through 13:35.

**Setting:** Restorative dental practice → pediatric dental practice

## What happens

At 13:30 Dr. Garcia sends Dr. Parker the treatment summary, a clinical note, the care plan and where to retrieve the post-operative radiograph. A separate note thanks Dr. Parker for the referral.

Summary: pulpal caries and periapical infection confirmed on tooth #4. Guardian consent obtained. Root canal therapy, core build-up and crown completed without complication. The post-operative radiograph shows adequate obturation and crown seating. No complications at completion.

Follow-up: routine follow-up at the next recall; monitor for post-restorative sensitivity; continue routine pediatric preventive care.

Dr. Parker retrieves the post-operative radiograph from Dr. Garcia's imaging server, as the original DICOM image. At 13:35 Dr. Garcia's practice completes the `Task`, and Dr. Parker's practice closes the referral.

## What Linda Sees (patient-facing)

📱 *"Joe's treatment is complete. Dr. Parker has the report."*

## Key resources exchanged in this interaction

| Resource | Content |
|---|---|
| `ClinicalImpression` | Treatment summary and healing status |
| `DocumentReference` | Clinical note |
| `CarePlan` | Three follow-up items |
| `Procedure`, `Encounter` | The treatment visit and its three procedures |
| `ImagingStudy`, `Endpoint` | Post-operative periapical radiograph: DICOM identifiers and the imaging server's address |
| `List` (ARex manifest) | A copy of the radiograph, the fallback |
| `Communication` | Thank-you note |
| `Task` | `completed`, `outcome-final` |

## Why this matters for testing

1. Dr. Parker's system retrieves the DICOM image by SMART Imaging Access, the reverse of Interaction 1.
2. The clinical items go to the chart. The thank-you note does not.
3. The referral identifier finds two ARex manifests, one from Interaction 1 and this one.
4. Dr. Garcia's practice sends the referral back as it received it. Dr. Parker's practice sets it to `completed`.
5. Linda's message is sent when the `Task` reaches `outcome-final`.

## What's deliberately NOT part of this interaction

- Claims (Interaction 5).
