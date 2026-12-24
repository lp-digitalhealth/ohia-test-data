# UC05-I1: Oral Appliance Order and Dental Referral

**Corresponds to:** 2026-03-13, 09:00 through 09:31.

**Setting:** River City Sleep Medicine → First Coast Dental Sleep Center; River City Sleep Medicine ↔ Florida Blue HMO

## What happens

Maya returns to Dr. Nanduri after a three-week APAP trial for moderate OSA (REI 22.6 events/hour, oxygen nadir 83%, Epworth 15). She reports mask claustrophobia, air leak and facial irritation. The adherence download shows use on 9 of 21 nights, with 3 nights over four hours. Dr. Nanduri documents PAP intolerance and reviews alternatives. Maya prefers oral appliance therapy.

Dr. Nanduri orders a custom titratable mandibular advancement device (`E0486`). At order signing, Florida Blue returns that prior authorization is required under the medical DME benefit and that a dental candidacy assessment must be included.

At 09:30 Dr. Nanduri refers Maya to Dr. Mercer for candidacy evaluation and oral appliance therapy. The referral includes the sleep study, PAP adherence report, appliance order and coverage.

## What Maya Sees (patient-facing)

📱 *"Referral sent to First Coast Dental Sleep Center."*

## Key resources exchanged in this interaction

| Resource | Content |
|---|---|
| `ServiceRequest` (referral) | Candidacy evaluation and treatment |
| `Task` | `requested`, `referral-sent` |
| `ServiceRequest` (order) | `E0486` |
| `Condition` | OSA, `G47.33` |
| `DiagnosticReport`, `Observation` | HSAT report, REI, oxygen nadir, Epworth, STOP-Bang score |
| `Observation`, `DocumentReference` | PAP intolerance, nights used, adherence report |
| `Coverage` | Florida Blue myBlue HMO |

## Why this matters for testing

1. The payer's documentation requirements are returned before the referral is sent.
2. The dental practice receives the sleep study and PAP history with the referral.
3. The appliance order and the referral are separate `ServiceRequest`s.

## What's deliberately NOT part of this interaction

- PCP referral, initial HSAT and APAP trial (loaded as background).
- Appointment scheduling.
