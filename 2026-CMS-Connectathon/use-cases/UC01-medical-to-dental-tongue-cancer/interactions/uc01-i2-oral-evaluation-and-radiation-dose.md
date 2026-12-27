# UC01-I2: Oral Evaluation and Radiation Dose

**Corresponds to:** 2026-07-09, 14:00 through 2026-07-10, 11:00.

**Setting:** Penn Dental Medicine ↔ Fox Chase Cancer Center

## What happens

On July 9 Dr. Bellweather examines John (`D0150`) and takes two periapical radiographs (`D0220` for #4, `D0230` for #30) and a panoramic radiograph (`D0330`).

| Tooth | Finding | Plan |
|---|---|---|
| #4 | Deep caries, periapical infection; non-restorable | Extract |
| #30 | Advanced periodontitis with bone loss; poor prognosis | Depends on the radiation dose |
| #17 | Full bony impaction; no symptoms, no pathology | Leave in place, monitor |

At 15:30 he asks Fox Chase for the expected dose at #30.

On July 10 Dr. Nandakumar returns 52 Gy, an estimate before the planning CT. The guideline advises against extraction where the jaw has received 50 Gy or more. Dr. Bellweather plans to extract #30 before radiation.

## What John Sees (patient-facing)

No notification.

## Key resources exchanged in this interaction

| Resource | Content |
|---|---|
| `Encounter`, `Procedure` | Oral evaluation, July 9 |
| `Condition` × 3 | Dental findings, as text, with tooth number |
| `DiagnosticReport` × 3 | Two periapical radiographs, one panoramic |
| `Task` | `accepted`; the dose request in `note` |
| `Observation` | 52 Gy at tooth #30, `preliminary` |

## Why this matters for testing

1. The dose returns as a number for one tooth. No LOINC code exists; the code is text.
2. The question travels as a note on the open referral `Task`, not as a second `Task`.
3. Dental findings carry no diagnosis code.

## What's deliberately NOT part of this interaction

- Image retrieval. The radiograph reports are included, the images are not.
- The dose map from the planning system.
