# UC01-I1: Radiation Order, Coverage Requirements and Dental Referral

**Corresponds to:** 2026-07-06, 09:40 through 2026-07-07, 08:00.

**Setting:** Fox Chase Cancer Center ↔ Independence Blue Cross; Fox Chase Cancer Center → Penn Dental Medicine

## What happens

On July 6 Dr. Whitfield sees John, 63, with squamous cell carcinoma of the right lateral border of the tongue (`C02.1`) and metastatic right neck nodes (`C77.0`), T3 N2b M0, stage IVA. John has declined surgery. Dr. Whitfield orders IMRT to the tongue and neck (`77301`, `77338`), 70 Gy in 35 fractions, with concurrent cisplatin. Planned start August 10.

IBX returns that prior authorization is required for IMRT. The questionnaire fills from the record. One item stays open: the dentist's consultation.

Dr. Whitfield refers John to Dr. Bellweather for an oral evaluation before radiation. The referral carries:

- Diagnosis and stage
- Radiation order and planned start
- Lisinopril, atorvastatin, and oxycodone with acetaminophen, from the personal health record app John chose
- Penicillin allergy (hives)

Penn Dental accepts on July 7 and schedules John for July 9.

## What John Sees (patient-facing)

📱 *"Penn Dental Medicine accepted your referral. Your visit is July 9 at 2:00 PM."*

## Key resources exchanged in this interaction

| Resource | Content |
|---|---|
| `ServiceRequest` (IMRT) | The order that triggers the coverage check |
| `Questionnaire`, `QuestionnaireResponse` | IBX's form; `in-progress`, item 4 unanswered |
| `ServiceRequest` (referral) | `REF-2026-UC01-001`, to be seen by 2026-07-27, code as text |
| `Task` | `requested`; then `accepted`, owner Dr. Bellweather |
| `Condition`, `Observation` | Diagnosis, neck nodes, stage |
| `List`, `MedicationRequest`, `AllergyIntolerance` | Medicines John reported, penicillin allergy |

## Why this matters for testing

1. The coverage check at order signing leads to the dental referral.
2. The questionnaire is saved with one item open and is finished in Interaction 4.
3. Medicines from John's app arrive marked as patient-reported.

## What's deliberately NOT part of this interaction

- Eligibility (X12 270 / 271).
- Referrals to medical oncology, audiology, nutrition, and speech and swallowing therapy.
- Insurance on the referral. The dental practice receives it as a separate record.
