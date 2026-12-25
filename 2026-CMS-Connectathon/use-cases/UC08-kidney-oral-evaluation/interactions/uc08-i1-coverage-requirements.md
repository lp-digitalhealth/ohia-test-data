# UC08-I1: Coverage Requirements

**Applies to:** UC08A only.

**Corresponds to:** 2027-02-02, 09:20.

**Setting:** The Kidney and Hypertension Center ↔ Humana

## What happens

Dr. Helen Voss sees Angela at 09:00. Angela has ESRD from type 2 diabetes and has been on hemodialysis for 14 months. Dr. Voss plans to refer her for a kidney transplant.

At 09:20 the office checks Angela's coverage. Humana requires a prior authorization for the transplant. The documentation includes a dentist's oral evaluation report. ⚠️

## What Angela Sees (patient-facing)

Nothing.

## Key resources exchanged in this interaction

No FHIR files yet.

| Resource | Content |
|---|---|
| CDS Hooks request and card (CRD) | `order-sign` for the transplant referral; prior authorization required |
| `Questionnaire` (DTR) | Documentation Humana needs, including the oral evaluation report |

## Why this matters for testing

1. Dr. Voss's system asks Humana for coverage requirements when the transplant referral is ordered.
2. Humana returns the prior authorization requirement.
3. Humana lists the oral evaluation report as documentation.

## What's deliberately NOT part of this interaction

- Submitting the prior authorization (Interaction 7).
- The dental referral (Interaction 2).

## To confirm

- Humana's requirement for the transplant, and the oral evaluation report as documentation.
- Whether the nephrologist or the transplant center requests the prior authorization.
