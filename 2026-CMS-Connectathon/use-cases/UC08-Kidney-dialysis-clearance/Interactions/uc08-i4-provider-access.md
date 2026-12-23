# UC08-I4: Provider Access

**Corresponds to:** 2027-02-04, 09:50.

## What happens

Northside's system retrieves Angela's medication history from her medical health plan.

- **UC08A:** Humana returns it through the Provider Access API.
- **UC08B:** Medicare returns it through a provider data API.

The history shows Plavix and her other prescriptions. It does not show her daily aspirin, which she buys over the counter, or the drugs she receives at dialysis.

## Why this matters for testing

1. Northside retrieves a patient's data from her medical health plan.
2. The plan returns data because Northside has a treatment relationship with Angela.
3. Northside's system shows the plan's medication history apart from Angela's list.
4. Aspirin appears in Dr. Voss's referral and on Angela's list, and not in the plan's history.

The content of the history is assumed. The Provider Access API in the CMS rule does not apply to Original Medicare, so the path in UC08B is not confirmed.

## What's deliberately NOT part of this interaction

- Angela's own list (Interaction 3).
- Cost and payment data.
- Any exchange between Northside and Dr. Voss's office.
