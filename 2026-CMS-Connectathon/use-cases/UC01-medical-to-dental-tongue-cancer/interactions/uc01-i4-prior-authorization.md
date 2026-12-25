# UC01-I4: Prior Authorization

**Corresponds to:** 2026-07-29, 08:45 through 2026-08-04, 13:00.

**Setting:** Fox Chase Cancer Center ↔ Independence Blue Cross; Independence Blue Cross → John's app

## What happens

On July 29 Dr. Whitfield's office opens the saved questionnaire. The oral evaluation report answers the open item. The office submits the prior authorization for IMRT (`77301`, `77338`) for `C02.1`, stage IVA, as a standard request. Attached:

- Oral evaluation report
- Completed questionnaire
- Pathology report
- Imaging report
- Tumor board note

IBX approves on August 4 (`IBX-PA-20260804-001`, valid through February 4, 2027).

## What John Sees (patient-facing)

📱 *"Your radiation treatment is approved."*

## Key resources exchanged in this interaction

| Resource | Content |
|---|---|
| `QuestionnaireResponse` | `completed`; item 4 points to the oral evaluation report |
| `Claim` | Prior authorization request, two services, five attachments |
| `DocumentReference` | The oral evaluation report, as sent to IBX |
| `ClaimResponse` | Approval of both services, with the authorization number |
| `ExplanationOfBenefit` | The decision, in John's app |

## Why this matters for testing

1. The report answers the open item without re-entry.
2. The request is for the radiation. The extractions are evidence, not requested services.
3. This notification comes from the payer, not from the referral `Task`.

## What's deliberately NOT part of this interaction

- X12 278.
- Billing for the radiation or the dental care.
- The dentist's consultation rule as real policy. It is a test rule.
