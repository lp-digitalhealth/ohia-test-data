# UC03-I2: Medical Records Before the Visit

**Corresponds to:** 2026-08-06, one week before the dental visit.

**Setting:** Northeast Medical Group → Connie → Cornell Scott-Hill Health Center

## What happens

Timothy's grandparents will bring him to the dentist. They know that he has diabetes and who his pediatrician is.

Dr. Smith's practice sends his records from Epic through Connie, as discrete data:

- Type 1 diabetes, gingivitis, tobacco smoke exposure
- Insulin lispro, as reported by the family
- CGM and insulin pump
- Care team: pediatrician, endocrinologist, dietitian
- The May oral health assessment, the diabetes flag and the well-child visit

Dr. Watson reviews them before the visit.

## What Timothy's Parent Sees (patient-facing)

Nothing.

## Key resources exchanged in this interaction

| Resource | Content |
|---|---|
| `Bundle` (collection) | The records, 11 resources |
| `Task` | Tracks this delivery. Separate from the referral `Task` |
| `Provenance` | Dr. Smith as author, Connie as transmitter |
| `AuditEvent` | Connie's log of the routing |

## Why this matters for testing

1. The records arrive a week before the visit, not with the referral.
2. The dental system stores diagnoses, medicine, devices and care team as separate records, not as a document.
3. The insulin is shown as reported by the family.
4. The parent is not notified.

## What's deliberately NOT part of this interaction

- Laboratory results. No HbA1c is in the records.
- A change to the referral or its `Task`.
