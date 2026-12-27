# UC07-I5: Billing Two Practices

**Corresponds to:** 2026-07-23, 08:00 and 08:30.

**Setting:** Pediatric dental practice → DentaQuest; restorative dental practice → DentaQuest

## What happens

Each practice bills DentaQuest for its own work.

| Time | Practice | Services | Charge (USD) |
|---|---|---|---:|
| 08:00 | Dr. Parker | 2026-07-08: limited oral evaluation (D0140), periapical radiograph of tooth #4 (D0220), bitewing radiograph (D0270) | 130 |
| 08:30 | Dr. Garcia | 2026-07-22, tooth #4: root canal therapy (D3320), build-up (D2950), crown (D2740). Authorization `TX-DQ-PA-2026-061204` on the claim | 2,260 |

DentaQuest processes both claims on July 27 and pays on July 28. The amounts are invented for this test.

## What Linda Sees (patient-facing)

No message.

## Key resources exchanged in this interaction

| Resource | Content |
|---|---|
| X12 837D | One claim from each practice, to payer ID `CX014` |
| X12 835 | DentaQuest's payment for each claim |
| `ExplanationOfBenefit` (claims sharing) | The same two claims in FHIR, as submitted, with charges and the authorization number |

The X12 messages are not in the test data.

## Why this matters for testing

1. The authorization number from Interaction 2 is on the restorative claim.
2. DentaQuest can match both claims to the referral notice from Interaction 1.
3. The claims carry CDT codes only.

## What's deliberately NOT part of this interaction

- Prior authorization (Interaction 2).
- What Linda sees of the claims (Interaction 6).
