# UC03-I4: Reports to Both Doctors

**Corresponds to:** 2026-08-13, after the dental visit.

**Setting:** Cornell Scott-Hill Health Center → Connie → Northeast Medical Group and Yale Children's Diabetes Program

## What happens

Dr. Watson sends two reports at the same time.

**To Dr. Smith:** aggressive periodontitis, localized, slight; scaling and root planing planned, authorization requested; oral hygiene taught; recall in six months ⚠️. He asks her to reinforce oral hygiene at medical visits.

**To the endocrinologist:** the diagnosis and planned treatment. Periodontitis exacerbates glycemic dysregulation, and poor glycemic control accelerates periodontal disease progression. Periodontitis may also complicate insulin management. No HbA1c was in the records received. He recommends a review of the HbA1c trend in context of the periodontitis diagnosis, and asks that the family be advised on the oral-systemic connection — improved glycemic control supports periodontal healing.

Once both reports are delivered, the referral `Task` closes. Dr. Smith's practice then completes the referral.

## What Timothy's Parent Sees (patient-facing)

📱 *"Timothy's dental visit summary and care plan are available."*

## Key resources exchanged in this interaction

| Resource | Content |
|---|---|
| `ClinicalImpression` × 2 | One report for each doctor |
| `Flag` | Periodontitis may worsen glycemic control |
| `CarePlan` | Home care, planned treatment, recall, coordination with the diabetes team |
| `Task` (delivery) × 2 | One for each report |
| `Provenance` × 2, `AuditEvent` × 2 | Author and routing of each report |
| `Task` (referral) | `completed`, `outcome-final` |
| `ServiceRequest` (referral) | `completed`, by Dr. Smith's practice |

## Why this matters for testing

1. Connie routes two different reports to two organizations.
2. The endocrinologist was not part of the referral and still gets the result.
3. The two flags point in opposite directions: diabetes to gums in Interaction 1, gums to diabetes here.
4. The dental practice closes the `Task`. Only the referring practice closes the referral.

## What's deliberately NOT part of this interaction

- The prior authorization decision. It is still open on this date.
- The endocrinologist's answer.
