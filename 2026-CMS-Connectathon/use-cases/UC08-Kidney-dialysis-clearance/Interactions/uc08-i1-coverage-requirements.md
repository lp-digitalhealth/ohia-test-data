# UC08-I1: Coverage Requirements

**Applies to:** UC08A only.

**Corresponds to:** 2027-02-02, 09:20.

## What happens

Dr. Helen Voss, Angela's nephrologist, plans to refer her for a kidney transplant. Dr. Voss's office checks Angela's coverage with Humana.

Humana requires a prior authorization for the transplant. It lists a dentist's oral evaluation report as part of the documentation.

## Why this matters for testing

1. Dr. Voss's system asks Humana for coverage requirements when the transplant referral is ordered.
2. Humana returns the prior authorization requirement.
3. Humana returns the documentation it needs, including the oral evaluation report.

Humana's requirements are assumed. Whether a nephrologist or the transplant center makes this request is also not confirmed.

## What's deliberately NOT part of this interaction

- Submitting the prior authorization (Interaction 7).
- The dental referral (Interaction 2).
- UC08B. Original Medicare requires no prior authorization.
