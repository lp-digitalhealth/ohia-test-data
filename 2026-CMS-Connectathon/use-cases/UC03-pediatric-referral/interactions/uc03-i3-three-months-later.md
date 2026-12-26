# UC03-I3: Dental Visit and Prior Authorization

**Corresponds to:** 2026-08-13 (visit and request) and 2026-09-02 (approval).

**Setting:** Cornell Scott-Hill Health Center ↔ Connie ↔ BeneCare and Gainwell

## What happens

**Visit, August 13.** Timothy comes with his grandparents. Dr. Watson has his records.

- Comprehensive oral evaluation (`D0150`) and periodontal risk assessment
- 4–5 mm pockets with bleeding, lower right and lower left posterior; early attachment loss ⚠️
- Two bitewings (`D0272`): bone loss at the lower right and lower left first primary molars ⚠️
- Diagnosis: aggressive periodontitis, localized, slight. The gingivitis seen in May was the visible part of it
- Early-stage periodontitis (aggressive periodontitis, localized, slight), consistent with the accelerated periodontal disease trajectory associated with poorly controlled Type 1 diabetes. Unusual to see in a seven-year-old. Aggressive, not chronic: chronic periodontitis is a slow adult disease, whereas the rapid breakdown seen here in a child with poorly controlled Type 1 diabetes is the aggressive pattern.
- Plan: scaling and root planing, lower right and lower left quadrants (`D4341` × 2), to remove supragingival and subgingival plaque and calculus
- The hygienist gives oral hygiene education to Timothy and his grandmother, including proper brushing technique, floss instruction, and age-appropriate toothpaste guidance (`D1330`). Timothy is sent home with a toothbrush, toothpaste, and floss

**Prior authorization.** Dr. Watson signs the order, and the plan returns that prior authorization is required. The questionnaire is completed from the record. The request goes through Connie to BeneCare for intake and Gainwell for the decision, with the risk assessment and the radiograph report. Gainwell retrieves the two images.

Gainwell approves on September 2 (`CT-HUSKYB-PA-2026-00318`, valid through December 2, 2026).

## What Timothy's Parent Sees (patient-facing)

Nothing.

## Key resources exchanged in this interaction

| Resource | Content |
|---|---|
| `Task` (referral) | `in-progress` |
| `Encounter`, `Procedure` × 3 | The visit; `D0150`, `D0272`, `D1330` |
| `Observation` × 2, `Condition` | Periodontal findings; tooth development; the diagnosis, as text |
| `DiagnosticReport` × 2 | Risk assessment; bitewings |
| `ServiceRequest` | Order for scaling and root planing |
| `QuestionnaireResponse` | The completed questionnaire |
| `Claim`, `ClaimResponse` | The request and the approval |
| `List`, `DocumentReference` × 2 | ARex manifest and the two images, available until September 12 |

## Why this matters for testing

1. The prior authorization fires at the treatment order, not at the referral.
2. BeneCare takes the request in; Gainwell decides.
3. The plan retrieves the images by reference before the manifest expires.
4. The order stays `active`. Treatment has not been done.
5. A child with both baby and adult teeth fits the ODE profiles.

## What's deliberately NOT part of this interaction

- The scaling and root planing. The use case ends with the approval.
- X12 278.
