# UC05-I2: Dental Assessment and Prior Authorization

**Corresponds to:** 2026-03-16, 10:00 through 2026-03-20, 09:14.

**Setting:** First Coast Dental Sleep Center → River City Sleep Medicine; First Coast Dental Sleep Center ↔ Florida Blue HMO

## What happens

On March 16 First Coast accepts the referral.

On March 18 Dr. Mercer examines Maya (`D0150`) and takes a panoramic radiograph (`D0330`) and digital intraoral scans. Findings:

- Periodontal status stable, no active infection
- No unstable dentition
- No pattern of missing teeth that compromises appliance retention
- No TMJ contraindication
- Mandibular range of motion and protrusive range adequate for titration

Dr. Mercer documents that Maya is an appropriate candidate for a custom titratable mandibular advancement device, pending authorization.

On March 19 the practice completes Florida Blue's 18-question form and submits the prior authorization for `E0486`. The request includes the sleep study, PAP intolerance documentation, physician order and dental assessment.

Florida Blue approves it on March 20 (`AUTH-UC05-E0486-260320`, valid through June 30).

## What Maya Sees (patient-facing)

📱 *"Oral appliance approved — ready for fabrication."*

## Key resources exchanged in this interaction

| Resource | Content |
|---|---|
| `Task` | `accepted`, owner Dr. Mercer; then `in-progress`, `pa-approved` |
| `Procedure` | The exam |
| `DiagnosticReport`, eight `Observation`s | Readiness assessment and findings |
| `ImagingStudy`, `DocumentReference` | Panoramic radiograph, intraoral scans (links only) |
| `QuestionnaireResponse` | Payer form |
| `Claim`, `ClaimResponse` | Prior authorization request and approval |

## Why this matters for testing

1. The request references evidence from both the sleep practice and the dental practice.
2. The payer can distinguish the ordering physician from the rendering dentist.
3. Each dental finding is a discrete `Observation`. Infection, unstable dentition and TMJ contraindication are recorded as `false`.

## What's deliberately NOT part of this interaction

- Dental benefits. The appliance is covered as medical DME.
- Fabrication (Interaction 3).
- Image retrieval.
