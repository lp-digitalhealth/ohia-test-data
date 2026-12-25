# UC03-I1: Oral Health Assessment and Dental Referral

**Corresponds to:** 2026-05-14 through 2026-05-19.

**Setting:** Northeast Medical Group → Connie → BeneCare → Cornell Scott-Hill Health Center

## What happens

Timothy, 7, comes for a well-child visit. He has Type 1 diabetes, a CGM and an insulin pump, and has never seen a dentist.

Dr. Smith's oral health assessment:

- Both lower central baby incisors lost; one site empty, one adult tooth partly erupted
- Pain around the missing teeth
- Gingivitis (`K05.00`)
- Tobacco smoke at home (`Z77.22`)

No probing and no radiographs. She does not recognize how severe the disease is.

She flags the diabetes as a risk for periodontal disease and refers Timothy for a dental evaluation, routine priority. BeneCare's directory lists Dr. Watson: HUSKY B, accepting new patients, within 20 miles. The referral goes to his practice through Connie.

On May 19 Dr. Watson's practice accepts and books the first open appointment, August 13.

## What Timothy's Parent Sees (patient-facing)

📱 May 14: *"Dental referral created for Timothy."*

📱 May 19: *"Dental appointment confirmed: August 13 with Dr. Watson."*

## Key resources exchanged in this interaction

| Resource | Content |
|---|---|
| `ServiceRequest` | The referral: `K05.00`, `E10.9` |
| `Task` | `requested`, then `accepted` with Dr. Watson as owner |
| `Flag` | Diabetes raises periodontal, infection and healing risk |
| `Condition` | Gingivitis; diabetes from the existing record. Tobacco smoke exposure is recorded, and sent in Interaction 2 |
| `MedicationRequest`, `Device` × 2 | Insulin lispro from the family's app; CGM; pump |
| `Observation`, `DocumentReference` | The oral health assessment |
| `HealthcareService`, `PractitionerRole` | BeneCare's directory entry for Dr. Watson |
| `Appointment` | August 13, 09:00 |
| `Provenance` | Dr. Smith as author, Connie as transmitter |

## Why this matters for testing

1. The referral travels through a state HIE, not point to point.
2. The diabetes risk arrives as a `Flag`, not only as a problem on a list.
3. Notifications go to the parent.

## What's deliberately NOT part of this interaction

- Prior authorization. The evaluation is a covered service ⚠️.
- The full medical record. It is sent in Interaction 2.
- Radiographs. None were taken.
