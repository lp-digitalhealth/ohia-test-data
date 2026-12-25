# UC03 FHIR Resources by Interaction

Files for [UC03](../../../../use-cases/UC03-pediatric-referral/UC03-Pediatric-Referral.md), Timothy Jones, 7, HUSKY B. Setup, load order and expected results are in the [companion guide](../../../../companion-guides/UC03-companion-guide.md).

Each folder holds the new files of one interaction and a transaction Bundle with everything up to that interaction. Shared files are in [`../base/`](../base/) and [`../../../durable/`](../../../durable/).

| Bundle | Entries |
|---|---:|
| [`interaction-01-bundle.json`](interaction-01/interaction-01-bundle.json) | 44 |
| [`interaction-02-bundle.json`](interaction-02/interaction-02-bundle.json) | 48 |
| [`interaction-03-bundle.json`](interaction-03/interaction-03-bundle.json) | 70 |
| [`interaction-04-bundle.json`](interaction-04/interaction-04-bundle.json) | 80 |
| [`interaction-05-bundle.json`](interaction-05/interaction-05-bundle.json) | 81 |

## Interaction 1 — 2026-05-14 to 05-19

| File | Type | Purpose |
|---|---|---|
| `servicerequest-referral.json` | ServiceRequest | Referral, `REF-2026-UC03-001` |
| `task-referral-tracking.json` | Task | Referral `Task`: `requested`, `referral-sent` |
| `task-referral-tracking-accepted.json` | Task | Referral `Task`, version 2: `accepted`, May 19. In the Interaction 2 bundle |
| `appointment-dental.json` | Appointment | Dental visit, booked for August 13 |
| `encounter-01-well-child.json` | Encounter | Well-child visit, May 14 |
| `observation-oral-health-assessment.json` | Observation | Oral health assessment: gingivitis, tooth loss, pain, no dental home |
| `documentreference-oral-health-assessment.json` | DocumentReference | The same assessment as a text note |
| `observation-tobacco-smoke.json` | Observation | Tobacco smoke at home, as text |
| `condition-k05-00-gingivitis.json` | Condition | Gingivitis, `K05.00` |
| `condition-z77-22-tobacco.json` | Condition | Tobacco smoke exposure, `Z77.22` |
| `flag-diabetes-perio-risk.json` | Flag | Diabetes raises periodontal risk |
| `provenance-referral.json` | Provenance | Dr. Smith as author, Connie as transmitter |

The Interaction 1 Bundle has the `Task` as sent. The accepted version is in the Interaction 2 Bundle.

## Interaction 2 — 2026-08-06

| File | Type | Purpose |
|---|---|---|
| `bundle-preencounter-records.json` | Bundle | The records: 11 resources, type `collection` |
| `task-records-delivery.json` | Task | Tracks the delivery. Not the referral `Task` |
| `provenance-records-delivery.json` | Provenance | Dr. Smith as author, Connie as transmitter |
| `auditevent-records-routing.json` | AuditEvent | Routing by Connie |

## Interaction 3 — 2026-08-13, approved 09-02

| File | Type | Purpose |
|---|---|---|
| `task-referral-tracking-inprogress.json` | Task | Referral `Task`, version 3: `in-progress` |
| `appointment-dental-fulfilled.json` | Appointment | The appointment, `fulfilled`. Same resource as in Interaction 1 |
| `encounter-03-dental-eval.json` | Encounter | First dental visit, August 13 |
| `observation-periodontal-findings.json` | Observation | Pockets, bleeding, attachment loss, bone loss |
| `observation-tooth-development.json` | Observation | Baby and adult teeth present |
| `condition-periodontitis.json` | Condition | Aggressive periodontitis, localized, slight; text, no code |
| `diagnosticreport-perio-risk-assessment.json` | DiagnosticReport | Periodontal risk assessment |
| `diagnosticreport-bitewings.json` | DiagnosticReport | Bitewing report |
| `procedure-d0150-comprehensive-eval.json` | Procedure | Comprehensive oral evaluation, `D0150` |
| `procedure-d0272-bitewings.json` | Procedure | Two bitewings, `D0272` |
| `procedure-d1330-oral-hygiene.json` | Procedure | Oral hygiene instructions, `D1330` |
| `communication-oral-hygiene-education.json` | Communication | What was taught, to Timothy and his grandmother |
| `servicerequest-srp-order.json` | ServiceRequest | Order for scaling and root planing, `D4341`, two quadrants |
| `questionnaireresponse-srp-pa-dtr.json` | QuestionnaireResponse | Completed questionnaire |
| `claim-d4341-priorauth.json` | Claim | Prior authorization request |
| `arex-manifest-pa-radiographs.json` | List | ARex manifest, available until September 12 |
| `arex-entry-pa-bitewing-right.json` | DocumentReference | ARex entry, right bitewing |
| `arex-entry-pa-bitewing-left.json` | DocumentReference | ARex entry, left bitewing |
| `arex-provenance-pa-radiographs.json` | Provenance | ARex signature (placeholder) |
| `task-srp-pa-tracking.json` | Task | Tracks the prior authorization. Not the referral `Task` |
| `claimresponse-d4341-priorauth.json` | ClaimResponse | Approval, September 2 |

The image in `arex-payloads/` is a sample, not this patient's; see [`ATTRIBUTION.md`](../../../sample-images/ATTRIBUTION.md).

## Interaction 4 — 2026-08-13

| File | Type | Purpose |
|---|---|---|
| `clinicalimpression-summary-pediatrician.json` | ClinicalImpression | Report to Dr. Smith |
| `clinicalimpression-summary-endocrinologist.json` | ClinicalImpression | Report to the endocrinologist |
| `flag-perio-glycemic-risk.json` | Flag | Periodontitis may worsen glycemic control |
| `careplan-perio.json` | CarePlan | Home care, planned treatment, recall, coordination |
| `task-summary-delivery-pediatrician.json` | Task | Tracks delivery to Dr. Smith |
| `task-summary-delivery-endocrinologist.json` | Task | Tracks delivery to the endocrinologist |
| `provenance-summary-pediatrician.json` | Provenance | Author and transmitter, first report |
| `provenance-summary-endocrinologist.json` | Provenance | Author and transmitter, second report |
| `auditevent-summary-pediatrician.json` | AuditEvent | Routing by Connie, first report |
| `auditevent-summary-endocrinologist.json` | AuditEvent | Routing by Connie, second report |
| `task-referral-tracking-completed.json` | Task | Referral `Task`, version 4: `completed` |
| `servicerequest-referral-completed.json` | ServiceRequest | Referral as closed by the pediatric practice. In the Interaction 5 bundle |

The dental practice does not send the completed referral. The pediatric practice completes it after the reports arrive. See the CMS folder's `CLAUDE.md`, section 7.

## Interaction 5 — 2026-08-14

| File | Type | Purpose |
|---|---|---|
| `eob-timothy-dental-claims-sharing.json` | ExplanationOfBenefit | Claim data: `D0150`, `D0272`, `D1330` |
