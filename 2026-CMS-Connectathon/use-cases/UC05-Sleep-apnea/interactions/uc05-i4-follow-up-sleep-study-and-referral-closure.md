# UC05-I4: Follow-up Sleep Study and Referral Closure

**Corresponds to:** 2026-05-18, 11:00 through 2026-05-25, 09:11.

**Setting:** First Coast Dental Sleep Center → River City Sleep Medicine

## What happens

On May 18, after the third titration visit, Maya reports improved sleep and reduced daytime sleepiness. Titration is stable at 6.5 mm. Dr. Mercer sends Dr. Nanduri a treatment update stating that Maya is ready for follow-up HSAT, and completes the dental `Task`.

Dr. Nanduri orders a repeat HSAT with the appliance in place, performed the night of May 23.

| | February 14 | May 23 |
|---|---|---|
| REI | 22.6 events/hour | 7.8 events/hour |
| Oxygen nadir | 83% | 90% |

REI is reduced by about 65%. Mild residual OSA remains. On May 25 Dr. Nanduri documents that oral appliance therapy is effective, continues treatment with annual follow-up, and closes the referral.

## What Maya Sees (patient-facing)

📱 May 18: *"Your dental treatment is complete. Your sleep doctor will check the results."*

📱 May 25: *"Your oral appliance referral is complete."*

## Key resources exchanged in this interaction

| Resource | Content |
|---|---|
| `Communication`, `DiagnosticReport`, three `Observation`s | Dental treatment update |
| `Task` | `completed`, `outcome-final` (May 18) |
| `ServiceRequest`, `Procedure`, `DiagnosticReport`, `Observation` | Repeat HSAT |
| `ClinicalImpression` | Treatment effectiveness |
| `ServiceRequest` (referral) | `completed` by Dr. Nanduri (May 25). Separate file, not in a bundle |

## Why this matters for testing

1. The dental practice completes the `Task`. The referring physician completes the `ServiceRequest`.
2. The referral stays `active` from May 18 to May 25.
3. The two sleep studies can be compared: same measures, same units.

## What's deliberately NOT part of this interaction

- Annual follow-up.
