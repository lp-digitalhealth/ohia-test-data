# UC03-I3: Three Months Later

**Dates:** 2026-08-13 (evaluation, radiographs, prior authorization request), 2026-09-02 (approval), 2026-09-15 (treatment).

## What happens

**First dental visit, 2026-08-13.** Timothy, 7, comes with his grandparents. Dr. Watson has the records from interaction 2: Type 1 diabetes, insulin, pump, CGM, and the gingivitis recorded in May.

- Comprehensive oral evaluation (`D0150`) and periodontal risk assessment.
- Probing: localized 4–5 mm pockets with bleeding, lower right and lower left posterior; early attachment loss.
- Two bitewings (`D0272`): bone loss at the lower right and lower left first primary molars. No bone loss at the other teeth shown.
- Diagnosis: aggressive periodontitis, localized, slight. The gingivitis seen in May was the visible part of it.
- Plan: scaling and root planing, lower right and lower left quadrants (`D4341` ×2).
- The hygienist teaches Timothy and his grandmother brushing and flossing (`D1330`).

**Prior authorization.** `D4341` needs prior authorization under HUSKY B.

1. Dr. Watson signs the order. The CRD check returns the requirement.
2. The DTR form is completed from the record.
3. The PAS request goes to Gainwell through Connie, with the risk assessment and the radiograph report. BeneCare handles the intake.
4. Gainwell retrieves the two images by ARex.
5. Approved 2026-09-02, valid to 2026-12-02.

**Second dental visit, 2026-09-15.** Scaling and root planing, lower right and lower left quadrants.

## What Timothy's guardians see

Nothing in this interaction. The next notification is in interaction 4.

## Resources

| Step | Resources |
|---|---|
| First visit | `Encounter`, `Condition` (diagnosis in words), `Observation` ×2 (periodontal findings, tooth development), `DiagnosticReport` ×2 (risk assessment, bitewings), `Procedure` ×3 (`D0150`, `D0272`, `D1330`), `Communication` |
| Prior authorization | `ServiceRequest` (the order), `QuestionnaireResponse`, `Claim`, `ClaimResponse` (`preAuthRef`), `Task` |
| Radiographs to the plan | ARex: `List` (manifest), `DocumentReference` ×2, `Provenance` |
| Second visit | `Encounter`, `Procedure` ×2 (`D4341`, one per quadrant) |
| Referral | `Task`, now `in-progress`, with Dr. Watson as owner |

## What to test

- Mixed dentition and periodontal disease in a child, in the ODE profiles.
- The whole prior authorization cycle: routed by Connie, taken in by BeneCare, decided by Gainwell.
- The treatment is dated after the approval, and both `D4341` lines carry its number in interaction 5.
- The plan retrieves the images before the ARex manifest expires on 2026-09-12.

There is no LOINC code for a periodontal risk assessment score, so it is text.

## Assumed, for a dentist to confirm

- Timothy's age and all dates
- What the bitewings show, and whether other radiographs are needed
- The pocket depths
- `D4341` (four or more teeth in a quadrant) for a localized disease; `D4342` is for one to three teeth
- Home care teaching at the first visit
- Both reports sent only after the treatment, a month after the diagnosis
