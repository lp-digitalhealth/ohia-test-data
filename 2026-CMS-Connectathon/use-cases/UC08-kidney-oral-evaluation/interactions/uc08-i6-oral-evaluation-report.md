# UC08-I6: Oral Evaluation Report

**Corresponds to:** 2027-02-11, 10:00 through 2027-03-16, 11:35.

**Setting:** Northside Health Center → The Kidney and Hypertension Center

## What happens

Dr. Okafor treats Angela on non-dialysis days.

| Date | Treatment |
|---|---|
| Thu, February 11 | Tooth #19 extracted; roots at #3 removed (`D7140` × 2) |
| Tue, February 16 | Scaling and root planing, upper right and lower right (`D4341` × 2) |
| Thu, February 18 | Scaling and root planing, upper left and lower left (`D4341` × 2) |

No intraoperative or post-operative complications are recorded. The extraction sites are healing normally at the February 16 check.

On March 16 he re-evaluates her (`D0170`):

- Extraction sites are healed
- No swelling, drainage, or symptomatic tooth
- Bleeding on probing is markedly reduced
- No active oral infection identified on clinical and radiographic examination

At 11:30 he sends the oral evaluation report to Dr. Voss:

> Treatment complete. Tooth #19 extracted, roots at #3 removed, scaling and root planing completed. Extraction sites healed. No active oral infection. Periodontal maintenance every three months.

At 11:35 Dr. Voss's office closes the referral.

## What Angela Sees (patient-facing)

📱 *"Your dental treatment is complete. Northside sent the report to Dr. Voss."*

## Key resources exchanged in this interaction

| Resource | Content |
|---|---|
| `Encounter` (four), `Procedure` (seven) | Three treatment visits and the re-evaluation |
| `Observation` (two) | No active oral infection; extraction sites healed |
| `DiagnosticReport` | The oral evaluation report. Outcome: findings, treatment complete |
| `Task` | `in-progress`; then `completed`, `outcome-final`, with the report and procedures as output |
| `ServiceRequest` | `completed`, by Dr. Voss's office |
| `Provenance` | Author Dr. Okafor |

## Why this matters for testing

1. Dr. Voss's office receives the report as structured data on the referral from Interaction 2.
2. Scaling and root planing is recorded by quadrant.
3. Northside completes the `Task`. Dr. Voss's office completes the referral.

## What's deliberately NOT part of this interaction

- Prior authorization (Interaction 7).
- Claims (steps 8 and 9).
- Periodontal maintenance (`D4910`).
