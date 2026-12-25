# UC08-I7: Prior Authorization

**Applies to:** UC08A only.

**Corresponds to:** 2027-03-17, 09:00 through 2027-03-19, 13:00.

**Setting:** The Kidney and Hypertension Center ↔ Humana

## What happens

At 09:00 on March 17 Dr. Voss's office submits the prior authorization for the transplant, with Dr. Okafor's oral evaluation report attached.

Humana approves it on March 19. On March 22 Dr. Voss refers Angela to UC Health for transplant evaluation.

## What Angela Sees (patient-facing)

Not decided.

## Key resources exchanged in this interaction

No FHIR files yet.

| Resource | Content |
|---|---|
| `Claim` | Prior authorization request |
| `DiagnosticReport` | The oral evaluation report from Interaction 6 |
| `ClaimResponse` | Approval, with an authorization number |

## Why this matters for testing

1. The request carries the oral evaluation report.
2. Humana can see Dr. Okafor wrote the report.
3. Humana returns an approval with an authorization number.

## What's deliberately NOT part of this interaction

- The transplant center referral (step 10).
- Prior authorization for the dental services.

## To confirm

- Humana's requirement for the transplant.
- Who submits the request: the nephrologist or the transplant center.
- The attachment method: CDex `$submit-attachment` or ARex.
