# UC08-I2: Oral Evaluation Referral

**Corresponds to:** 2027-02-02, 11:00 through 11:30.

**Setting:** The Kidney and Hypertension Center → Northside Health Center

## What happens

Angela has had no dental care in more than three years. At 11:00 Dr. Voss refers her to Northside for an oral evaluation and treatment before transplant. She asks that Angela be seen by February 16.

The referral includes:

- Diagnoses: ESRD (`N18.6`), dialysis dependence (`Z99.2`), type 2 diabetes with diabetic CKD (`E11.22`), hypertensive CKD (`I12.0`), long-term insulin use (`Z79.4`)
- Medications, including clopidogrel, aspirin, and heparin at dialysis. No doses
- No known drug allergies
- Left forearm fistula. No blood pressure cuff or IV on that arm
- Coverage

At 11:30 Northside accepts and schedules Angela for February 4 at 10:00.

## What Angela Sees (patient-facing)

📱 *"Northside Health Center accepted your dental referral. Your visit is February 4 at 10:00."*

## Key resources exchanged in this interaction

| Resource | Content |
|---|---|
| `ServiceRequest` | Referral `REF-2027-008`, `active`, to be seen by February 16 (`occurrencePeriod.end`) |
| `Task` | `requested`, `referral-sent`; then `accepted`, `scheduled`, owner Northside |
| `DocumentReference` | Referral note |
| `Condition` (five), `AllergyIntolerance`, `Coverage` (two) | Sent with the referral |
| `Provenance` | Author Dr. Voss |

The same referral is available as [360X messages](../../../360x/README.md) for a practice that does not send FHIR.

## Why this matters for testing

1. Northside receives the referral from an unaffiliated practice and matches it to the right patient.
2. The requested service is text. No CPT or HCPCS code describes an oral evaluation before transplant.
3. Dr. Voss's office receives the acceptance by subscription.

## What's deliberately NOT part of this interaction

- Medication lists from Angela's app and Humana (Interactions 3 and 4).
- Dialysis schedule and labs (Interaction 5).
- Coverage requirements and prior authorization (Interactions 1 and 7).
