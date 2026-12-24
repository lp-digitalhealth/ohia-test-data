# UC08A FHIR test data — oral evaluation before kidney transplant

Angela Brooks, Humana Medicare Advantage. **Interactions 2 to 6 are built.** I1 and I7 wait for Humana's requirement to be confirmed. UC08B has no files.

- Story: [UC08A](../../../use-cases/UC08-Kidney-dialysis-clearance/UC08A-Kidney-Transplant-Dental-Clearance.md)
- Interactions: [summaries](../../../use-cases/UC08-Kidney-dialysis-clearance/interactions/README.md)
- What each file is for: [companion guide](../../../companion-guides/UC08-companion-guide.md)
- The same referral as 360X messages: [`360x/`](../../../360x/README.md)

Clinical content has not been reviewed by a nephrologist or a dentist.

## Tiers

| Tier | Location | Files |
|---|---|---:|
| Durable | `../../durable/` | 13 |
| Base | `base/` | 13 |
| Interactions | `interactions/interaction-02/` to `interaction-06/` | 60 resources, 5 bundles |

Each bundle is cumulative and loads by itself. All entries are `PUT` by id, so loading twice is safe.

## Modeling

- **Referral.** The requested service is text. No CPT or HCPCS code describes an oral evaluation before transplant.
- **One referral `Task`**, `task-dental-clearance-referral`. Four files hold its four versions. A bundle holds one.
- **Only the nephrology practice changes the `ServiceRequest`.** Its completed version is a separate file.
- **Medications in the referral** are in the note, as text, without doses (product owner, 2026-12-23).
- **Three medication sources stay apart:** the note (I2), Angela's list (I3), Humana's history (I4).
- **Information request (I5)** is a Da Vinci CDex data request, `partOf` the referral `Task`.
- **Dental findings are text.** Dentists do not code diagnoses. `K05.322`, `K04.7` and `K08.3` in the story are for the claim only.
- **The report (I6)** is a `DiagnosticReport` on `ode-oral-evaluation-report`, with the outcome "Findings, treatment complete".
- **CDT codes:** `D0150`, `D0330`, `D4341`. The full-mouth series, extractions and re-evaluation are text.
- **Subscriptions** match every `Task` for Angela, including the information request.
- File names and record ids that contain "clearance" are kept, because other systems load the data by them.

## Assumptions (not in the story)

- Humana's seven fills are all dated 2027-01-12.
- Dr. Voss is the prescriber of the medications on Angela's list.
- Visits have a start time and no end time.
- `Z99.2` onset, `2025-12`, is derived from "14 months".
- The fistula precaution in the referral note comes from the patient section of the story.
- Phone numbers, `.example.org` addresses and plan class values are synthetic. Humana has no address.
- `Coverage.type` uses `MCPOL` and `EHCPOL` as the nearest codes.
- Not verified: the nephrology practice's legal name, the Humana plan, contract ID and dental plan code, LOINC and RxNorm choices.

## Validation

HL7 validator 7.0.10 on 2026-12-24, with US Core 6.1.0, COW 1.0.0-ballot, CDex 2.0.0 and the ODE guide: 0 errors on the first and last bundles, every `Task` version and the completed referral. A file broken on purpose was reported.

Not built: the ODE billing rail and inextricable linkage extensions on the referral.
