# Durable resources (reusable across use cases)

Everything here is tied to a **real-world (or stably-synthetic) entity** - an institution, clinician, insurance plan, or a payer's rule set - not to any one patient's story. That is what makes it durable: the same file is loaded by every use case that involves that entity, and adding a new use case that reuses an existing organization or clinician means loading the file that is already here, not creating a new one.

A resource belongs in `durable/` if it answers "who/what is this entity in the real world?" rather than "what happened to this patient?". If it is specific to one patient's episode, it belongs in [`../purpose-built/`](../purpose-built/) instead.

## Subfolders

| Folder | Resource type(s) | Count |
|---|---|---|
| `organizations/` | Organization | 31 |
| `practitioners/` | Practitioner | 21 |
| `locations/` | Location | 16 |
| `endpoints/` | Endpoint (FHIR REST / WADO-RS addresses) | 28, and 3 files of other types that belong in the folders above |
| `healthcare-services/` | HealthcareService (Plan-Net directory entries) | 3 |
| `insurance-plans/` | InsurancePlan | 7 |
| `payer-rules/plan-definitions/` | PlanDefinition (CRD ECA rules) | 6 |
| `payer-rules/libraries/` | Library (CQL logic) | 6 |
| `payer-rules/questionnaires/` | Questionnaire (DTR templates) | 5 |
| `cds-hooks/` | CDS Hooks discovery configs (NOT FHIR resources) | 5 |

Counts are files on disk as of the UC01 change of 2026-12-25 (the earlier figures had fallen behind).

**UC01 (tongue cancer) added** `org-schuylkill-bend-family-medicine` (synthetic primary care practice), `pract-feldstrand` (primary care physician) and `pract-calloway` (otolaryngologist), for the diagnosis in the back story.

**UC07 (Texas Medicaid pediatric root canal) added** three organizations, two locations, two practitioners and three endpoints (see [`../README.md`](../README.md)), and the DentaQuest D3320 / D2950 / D2740 prior-authorization rule: `payer-rules/plan-definitions/plandef-dentaquest-d3320-d2950-d2740-pa-rule`, `payer-rules/libraries/lib-dentaquest-d3320-d2950-d2740-pa-logic` (a stub; the rule is in its description), `payer-rules/questionnaires/questionnaire-dentaquest-d3320-d2950-d2740-pa-dtr`, plus a second service in `cds-hooks/cds-hooks-discovery-dentaquest.json`. The rule is synthetic DentaQuest policy authored for the connectathon (owner-approved); the CDT codes themselves are real.

**UC07's Provider Access step (I2) added** `endpoints/endpoint-dentaquest-tx-provider-access`: DentaQuest's Provider Access API, at its own address. It is durable because it is the plan's endpoint, not Joe's episode; what the plan returns about Joe lives in `purpose-built/uc07-pediatric-rootcanal/interactions/interaction-02/provider-access/`. `org-dentaquest-tx` was not changed, so no existing bundle needed rebuilding.

**UC07's DICOM radiographs added** `endpoints/endpoint-pediatric-dicomweb` and `endpoints/endpoint-restorative-dicomweb` (WADO-RS).

**UC03 (Connecticut pediatric referral) added a net-new block of Connecticut entities:** organizations `org-nemg`, `org-cornell-scott`, `org-connie` (statewide HIE), `org-ctdhp`, `org-benecare` (ASO), `org-gainwell` (fiscal agent/payer), `org-yale-diabetes`; practitioners `pract-smith`, `pract-watson`, `pract-endo`, `pract-dietitian`; locations `loc-nemg`, `loc-cornell-scott`; endpoints `endpoint-nemg`, `endpoint-cornell-scott`, `endpoint-connie`, `endpoint-benecare`; the new `healthcare-services/` subfolder with `hs-cornell-scott-pediatric-dental` (the Plan-Net entry BeneCare returns); and `insplan-ctdhp-huskyb`. Note the Connecticut payer split: **Gainwell** is the claims payer (fiscal agent), while **CTDHP/BeneCare** runs the directory/referral coordination — there is no dental MCO.

**UC03's D4341 prior-authorization (fires after the dental visit, I3) added the CTDHP PA rule set:** `payer-rules/plan-definitions/plandef-ctdhp-d4341-pa-rule`, `payer-rules/libraries/lib-ctdhp-d4341-pa-logic`, `payer-rules/questionnaires/questionnaire-ctdhp-d4341-pa-dtr`, and `cds-hooks/cds-hooks-discovery-ctdhp` (the `order-sign` discovery config). Their notes capture the Connecticut routing/adjudication split — **Connie** routes, **BeneCare** takes PA intake, **Gainwell** runs DTR/PAS and adjudicates. Durable because they are the CTDHP/HUSKY B plan's rules, not Timothy's episode.

**UC04a (commercial teledentistry referral) added a net-new block:** organizations `org-meridian-teledental` (fictional teledentistry brand, POS 02), `org-barton-springs-dental` (fictional in-office practice, Austin, POS 11), `org-uc04-commercial-payer` (**Aetna Dental** — the real payer named in the source, synthetic EDI/endpoint); practitioners `pract-webb`, `pract-nair`; locations `loc-meridian-virtual` (telehealth, no physical site), `loc-barton-springs`; endpoints `endpoint-meridian-teledental`, `endpoint-barton-springs` (in-office **interim FHIR server**), `endpoint-uc04-commercial-payer`; and `insplan-uc04-commercial-ppo` (Aetna Dental PPO — teledentistry + endodontic benefit, **no PA**). No CRD payer-rule set was added: UC04a's commercial plan requires no prior authorization, so there is no PlanDefinition/Library/Questionnaire/CDS-Hooks entry for it. Meridian and Barton Springs are shared with (future) UC04b.

**UC08A (oral evaluation before kidney transplant, Humana Medicare Advantage) added** organizations `org-kidney-hypertension-center` (referring nephrology practice; legal name not yet looked up), `org-northside-health-center` (Cincinnati Health Department dental clinic), `org-uc-health` (transplant center, narrative step 10; not used by I2), `org-humana` and `org-humana-dental` (payer ID `73288` on the dental entity); practitioners `pract-helen-voss` (nephrologist) and `pract-samuel-okafor` (general dentist), both fictional; locations `loc-kidney-hypertension-center`, `loc-northside-health-center`; endpoints `endpoint-kidney-hypertension-center`, `endpoint-northside-health-center` (interim FHIR server), `endpoint-humana` (hypothetical address from the narrative); and `insplan-humana-medicare-advantage-2027`. No payer-rule set was added: I1 (coverage requirements) is not built yet.

**NPIs (2026-12-24).** Every NPI here is a test number from [`npi/registry.json`](../../npi/README.md). UC03 bills under the health center, `org-cornell-scott`.

## What is shared across more than one use case (the reuse payoff)

These are the files that prove the durable tier is doing its job - loaded by two use cases each:

- `organizations/org-south-congress-dental.json`, `organizations/org-austin-oral-surgery.json`
- `practitioners/pract-parker.json`, `practitioners/pract-maxil.json`
- `locations/loc-south-congress-dental.json`, `locations/loc-austin-oral-surgery.json`
- `endpoints/endpoint-south-congress-dental.json`, `endpoints/endpoint-austin-oral-surgery.json`

Everything else here is currently loaded by a single use case, but lives in `durable/` because it is entity-scoped and would be reused as-is by any future use case involving that same institution, clinician, or plan.

The full file-by-file manifest (which real-world entity each file represents, and which use cases consume it) is in the library master index: [`../README.md`](../README.md).

## CDS Hooks placement note
All four payers' `order-sign` discovery configs now live together in `cds-hooks/` (IBX, DentaQuest, commercial, and CTDHP). Previously two sat loose at the registry root and IBX's was mis-filed inside a UC01 interaction folder; they were consolidated here during the library reorg. Each interaction bundle that exercises a payer's hook still embeds its own inline copy, so moving the standalone files did not affect any bundle.
