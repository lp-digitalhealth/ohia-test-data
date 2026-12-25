# UC01-I3: Extractions and Oral Evaluation Report

**Corresponds to:** 2026-07-14, 10:00 through 2026-07-28, 11:35.

**Setting:** Penn Dental Medicine → Fox Chase Cancer Center

## What happens

On July 14 Dr. Bellweather extracts #4 and #30 (`D7210` × 2). Penicillin-class antibiotics are avoided. John is taught daily oral care.

On July 28 both sites are closed. No infection, no exposed bone.

Dr. Bellweather sends the oral evaluation report to Dr. Whitfield:

- **Findings:** #4, #30 and #17 as in Interaction 2; 52 Gy expected at #30
- **Treatment:** #4 and #30 extracted July 14
- **Healing:** both sites closed; no infection, no exposed bone
- **Left in place:** #17
- **Follow-up:** dental visits during and after radiation; avoid extractions in the high-dose area

Dr. Whitfield's office closes the referral.

## What John Sees (patient-facing)

📱 *"Penn Dental Medicine sent your oral evaluation report to Fox Chase Cancer Center."*

## Key resources exchanged in this interaction

| Resource | Content |
|---|---|
| `Task` | `in-progress` July 14; `completed` July 28, with the report, findings and extractions as output |
| `Procedure` × 2 | Extractions, `D7210`, by tooth |
| `Observation` × 3 | Extraction sites, exposed bone, active infection |
| `DiagnosticReport` | Oral evaluation report (`ODEOralEvaluationReport`), `findings-treatment-complete` |
| `ServiceRequest` | `completed`, set by Dr. Whitfield's office |

## Why this matters for testing

1. The report arrives as structured data, with a readable copy inside.
2. The report states findings, treatment and healing. The decision to start radiation is Dr. Whitfield's.
3. The dental practice completes the `Task`. Only the referring office completes the `ServiceRequest`.

## What's deliberately NOT part of this interaction

- The mask and planning CT on July 21.
- Billing for the exam and extractions.
