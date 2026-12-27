# UC07-I2: Three Procedures, One Authorization

**Corresponds to:** 2026-07-09, 08:00 through 2026-07-15, 15:00.

**Setting:** Restorative dental practice ↔ DentaQuest

## What happens

On July 9 Dr. Garcia's staff enter the treatment plan for tooth #4: root canal therapy (D3320), a build-up (D2950) and a crown (D2740). DentaQuest answers that prior authorization is required.

Before the request, the coordinator reads what DentaQuest holds on Joe. Joe has been on the practice's attribution list since July 8. DentaQuest returns his coverage and two routine visits at Dr. Parker's practice: 2025-07-15 (exam, cleaning, four bitewings, fluoride varnish) and 2026-01-20 (exam, cleaning, fluoride varnish). Nothing on tooth #4. None of the three procedures done before. No earlier prior authorization. The July 8 visit is not there yet; Dr. Parker's practice bills it on July 23.

DentaQuest requires clinical notes documenting medical necessity, and images. The practice completes the plan's form from the chart. Decay extends to the pulp with periapical infection; the tooth is restorable; extraction is not indicated.

On July 10 at 09:00 the practice submits one request for the three procedures. At 09:05 DentaQuest retrieves the notes and copies of both radiographs.

On July 15 at 14:00, three business days later, DentaQuest approves all three. Authorization `TX-DQ-PA-2026-061204`, valid 2026-07-15 to 2027-01-11 (180 days). At 15:00 the practice books Joe for July 22 at 09:30.

## What Linda Sees (patient-facing)

📱 *"Joe's treatment is approved. Appointment July 22 at 9:30."*

## Key resources exchanged in this interaction

| Resource | Content |
|---|---|
| `Group`, `Coverage`, `ExplanationOfBenefit` | DentaQuest's record: attribution list, coverage, two earlier visits without amounts |
| `Questionnaire`, `QuestionnaireResponse` | DentaQuest's form and the practice's answers |
| `Task` (documentation) | Opened by DentaQuest's requirement, closed on approval |
| `Claim` | Prior authorization request, three lines, tooth #4 |
| `List` (ARex manifest), `Provenance` | Clinical notes and copies of both radiographs, each with its digest |
| `ClaimResponse` | Approval of each line, authorization number, validity |
| `Appointment` | 2026-07-22, 09:30 |
| `Task` (referral) | `in-progress`, `appointment-booked`, owner Dr. Garcia |

## Why this matters for testing

1. The practice reaches only the members on its attribution list, and the plan's claims carry no amounts.
2. The practice matches the plan's member, practices and dentists to its own by business identifiers.
3. Three procedures are sent and decided as one request, with a result for each line.
4. DentaQuest checks the digest of every document it retrieves. Test also a wrong digest, an expired grant and a manifest that cannot be retrieved.
5. Linda's message is sent when the `Task` reaches `appointment-booked`. The approval alone sends none.

The two earlier visits are invented, so that there is a record to read.

## What's deliberately NOT part of this interaction

- The consultation and consent (Interaction 3).
- Bulk export of the plan's records (`$davinci-data-export`).
- DICOM to the payer. DentaQuest receives copies by ARex.
