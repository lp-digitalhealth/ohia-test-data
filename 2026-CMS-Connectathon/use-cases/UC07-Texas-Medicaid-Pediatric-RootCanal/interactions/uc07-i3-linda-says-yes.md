# UC07-I3: Linda Says Yes

**Corresponds to:** 2026-07-22, from 09:30.

**Setting:** Restorative dental practice; eligibility check with DentaQuest

## What happens

Joe arrives at Dr. Garcia's office with his mother and guardian, Linda Castle. Dr. Garcia reviews the referral, the radiographs, Joe's medical history and his medications for surgical risk. Asthma; fluticasone and montelukast daily; albuterol rescue inhaler. Linda confirms these, and that they have the inhaler with them. Dr. Garcia confirms the diagnosis: pulpal caries and periapical infection, tooth #4.

At 09:35 the staff check eligibility with DentaQuest. Coverage is active, the authorization is on file, and nothing is owed.

Dr. Garcia explains the risks and benefits of the root canal therapy, build-up and crown to Joe and Linda. Linda consents on Joe's behalf.

From 10:00 Dr. Garcia completes the root canal therapy, build-up and crown on tooth #4.

## What Linda Sees (patient-facing)

At the visit: Dr. Garcia explains the risks and benefits of each procedure, and Linda consents. No app message.

## Key resources exchanged in this interaction

| Resource | Content |
|---|---|
| `Encounter` | Consultation; treatment |
| `CoverageEligibilityRequest`, `CoverageEligibilityResponse` | Active coverage, benefits used, authorization on file. The exchange itself is X12 270/271 |
| `Consent` | Given by Linda Castle (`RelatedPerson`) for D3320, D2950 and D2740 |
| `Procedure` | D3320, D2950, D2740, tooth #4 |

## Why this matters for testing

1. Eligibility is checked again on the day of treatment.
2. The `Consent` names Linda, not Joe, as the person who consents, and names the three procedures.
3. Each procedure is recorded separately and traces to the authorization number.

## What's deliberately NOT part of this interaction

- The report to Dr. Parker (Interaction 4).
- Claims (Interaction 5).
