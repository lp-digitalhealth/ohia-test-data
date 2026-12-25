# FHIR Resources Library

Loadable FHIR R4 test data for the OHIA CMS Connectathon. The library is split at the top level into two buckets so you can tell at a glance what is reusable from what is tied to a single patient's story:

| Bucket | Folder | Reusable? | What lives here |
|---|---|---|---|
| **Durable** | [`durable/`](durable/) | Yes, across every use case | Real-world (or stably-synthetic) institutions, clinicians, plans, and payer rules. Tied to the entity, not the story: an `Organization`, `Practitioner`, `Location`, `Endpoint`, `InsurancePlan`, the payer's CRD/DTR rule set (`PlanDefinition`/`Library`/`Questionnaire`), and CDS Hooks discovery configs. |
| **Purpose-built** | [`purpose-built/`](purpose-built/) | No, one episode only | Everything specific to one patient's episode, grouped by use case. Within each use case there are two sub-tiers: `base/` (reusable *within* that one use case) and `interactions/` (built for one specific step). |

```mermaid
graph TD
  root["fhir-resources/"] --> dur["durable/  (reuse across use cases)"]
  root --> pb["purpose-built/  (one episode only)"]
  dur --> reg["organizations, practitioners, locations,<br/>endpoints, healthcare-services, insurance-plans, payer-rules, cds-hooks"]
  pb --> uc["uc01 / uc02a / uc02b / uc03 / uc04a / uc05 / uc07 / uc08"]
  uc --> base["base/  (reusable WITHIN one use case:<br/>Patient, Coverage, Consent, PractitionerRole, Subscription)"]
  uc --> ix["interactions/  (purpose-built per step)"]
```

> **Also here:** [`purpose-built/g10-patient-api/`](purpose-built/g10-patient-api/) holds two complete patient charts (Joe Castle and Sarah Okonkwo) for read-only US Core patient-data testing. It is a separate copy with its own prefixed ids, not one of the three tiers below. Plain-English description: [`/documentation/g10-patient-record-what-we-added.md`](../../documentation/g10-patient-record-what-we-added.md).

## The three tiers, precisely

1. **Durable** (`durable/`) - tied to a real-world institution / clinician / plan, so the same file is loaded by any use case that involves that entity. Example: `org-south-congress-dental` and `pract-maxil` are loaded by both UC02a and UC02b.
2. **Use-case base** (`purpose-built/<uc>/base/`) - the stable fixtures of one patient's episode: the `Patient`, their `Coverage`, `Consent`, the `PractitionerRole` pairings for this episode, and the patient-app `Subscription`. Reused across every interaction of that use case, but **not** across use cases (e.g. Frank Castle is modeled separately in `uc02a/base` and `uc02b/base` because his coverage differs).
3. **Per-interaction** (`purpose-built/<uc>/interactions/interaction-0N/`) - the transactional content of one integration point: `Encounter`, `Condition`, `ServiceRequest`, `Task`, `Procedure`, etc., plus a self-contained transaction `Bundle`.

## Load order

Durable first, then a use case's base, then the interaction you want:

```
durable/**                                   (load once; shared by everything)
purpose-built/<uc>/base/**                    (the episode's fixtures)
purpose-built/<uc>/interactions/interaction-0N/**   (the step under test)
```

Or just load the interaction's `interaction-0N-bundle.json` - each is **self-contained** (it inlines the durable + base + prior-interaction resources it needs, via `urn:uuid` fullUrls and logical references, so a single bundle load reproduces the full state at that interaction).

## Durable manifest (what is reusable, and who uses it)

Note: practitioner/role files are named for the fictional identity they contain (e.g. `pract-whitfield.json`), matching the resource `id` and every reference across the library.

### Organizations - `durable/organizations/`
| File | Real-world entity | Used by |
|---|---|---|
| `org-fccc.json` | Fox Chase Cancer Center (oncology) | UC01 |
| `org-ibx.json` | Independence Blue Cross (medical payer) | UC01 |
| `org-penndental.json` | Penn Dental Medicine | UC01 |
| `org-schuylkill-bend-family-medicine.json` | Schuylkill Bend Family Medicine (synthetic) | UC01 |
| `org-dentaquest.json` | DentaQuest (TX Medicaid dental payer) | UC02a |
| `org-south-congress-dental.json` | South Congress Dental Care (general dentistry, fictional) | UC02a, UC02b |
| `org-austin-oral-surgery.json` | Austin Oral Surgery (real USOSM partner) | UC02a, UC02b |
| `org-commercial-dental-ppo.json` | Commercial Dental PPO (synthetic payer) | UC02b |
| `org-nemg.json` | Northeast Medical Group / Yale New Haven Health pediatrics | UC03 |
| `org-cornell-scott.json` | Cornell Scott-Hill Health Center (pediatric dental FQHC) | UC03 |
| `org-cornell-scott-dental.json` | The health center's pediatric dental clinic, a subpart with its own test NPI (`partOf` `org-cornell-scott`) | not used yet |
| `org-connie.json` | Connie — Connecticut statewide HIE (routing hub) | UC03 |
| `org-ctdhp.json` | Connecticut Dental Health Partnership (HUSKY dental plan brand) | UC03 |
| `org-benecare.json` | BeneCare Dental Plans (ASO administering CTDHP) | UC03 |
| `org-gainwell.json` | Gainwell Technologies (DSS fiscal agent / claims payer) | UC03 |
| `org-yale-diabetes.json` | Yale Children's Diabetes Program (endocrinology) | UC03 |
| `org-meridian-teledental.json` | Meridian Teledental (teledentistry platform, fictional) | UC04a |
| `org-barton-springs-dental.json` | Barton Springs Dental Group (general dentistry, Austin, fictional) | UC04a |
| `org-uc04-commercial-payer.json` | Aetna Dental (commercial payer, real; synthetic identifiers) | UC04a |
| `org-pediatric-dental-tx.json` | Pediatric Dental Practice — Texas (referring practice, fictional; synthetic NPI) | UC07 |
| `org-restorative-dental-tx.json` | Restorative Dental Practice — Texas (receiving practice, fictional; synthetic NPI) | UC07 |
| `org-dentaquest-tx.json` | DentaQuest USA Insurance Company, Inc. (Texas Medicaid dental payer, real; Payer ID CX014; synthetic endpoint). Separate from `org-dentaquest` (UC02a) | UC07 |

### Practitioners - `durable/practitioners/`
| File | Display (content) | Role | Used by |
|---|---|---|---|
| `pract-whitfield.json` | Dr. Marcus Whitfield, MD | Radiation Oncology | UC01 |
| `pract-osei.json` | Dr. Renata Osei, MD, FACS | Surgical Oncology | UC01 |
| `pract-bellweather.json` | Dr. Andrew Bellweather, DMD | Oral Medicine | UC01 |
| `pract-nandakumar.json` | Priya Nandakumar, MS | Medical Physics (radiation dose) | UC01 |
| `pract-feldstrand.json` | Dr. Nora Feldstrand, MD | Family Medicine (back story) | UC01 |
| `pract-calloway.json` | Dr. Idris Calloway, MD | Otolaryngology (back story) | UC01 |
| `pract-parker.json` | Dr. Mary Parker, DDS | General Dentistry | UC02a, UC02b |
| `pract-maxil.json` | Dr. Alex Maxil, DDS, MD | Oral & Maxillofacial Surgery | UC02a, UC02b |
| `pract-smith.json` | Dr. Laura Smith, MD | Pediatrics (referring) | UC03 |
| `pract-watson.json` | Dr. David Watson, DDS | Pediatric Dentistry (receiving) | UC03 |
| `pract-endo.json`, `pract-dietitian.json` | Endocrinologist, Dietitian (names withheld) | Care-team members | UC03 |
| `pract-webb.json` | Dr. Marcus Webb, DDS | Teledentistry (referring) | UC04a |
| `pract-nair.json` | Dr. Priya Nair, DDS | General Dentistry (receiving) | UC04a |
| `pract-mary-parker.json` | Dr. Mary Parker, DDS (pediatric; a different record from UC02a's `pract-parker`) | Pediatric Dentistry (referring) | UC07 |
| `pract-max-garcia.json` | Dr. Maximilian Garcia, DDS | General Dentistry (receiving) | UC07 |

### Locations - `durable/locations/`
| File | Entity | Used by |
|---|---|---|
| `loc-fccc-radonc.json` | FCCC Radiation Oncology | UC01 |
| `loc-penndental.json` | Penn Dental Medicine | UC01 |
| `loc-south-congress-dental.json` | South Congress Dental Care | UC02a, UC02b |
| `loc-austin-oral-surgery.json` | Austin Oral Surgery - Central Austin | UC02a, UC02b |
| `loc-nemg.json` | Northeast Medical Group - Pediatrics, New Haven | UC03 |
| `loc-cornell-scott.json` | Cornell Scott-Hill Health Center - Dental | UC03 |
| `loc-meridian-virtual.json` | Meridian Teledental - Virtual Care (POS 02, no physical site) | UC04a |
| `loc-barton-springs.json` | Barton Springs Dental Group (POS 11, Austin) | UC04a |
| `loc-pediatric-dental-tx.json` | Pediatric Dental Practice — Texas (POS 11; no street address in the narrative) | UC07 |
| `loc-restorative-dental-tx.json` | Restorative Dental Practice — Texas (POS 11; no street address in the narrative) | UC07 |

### Endpoints - `durable/endpoints/`
`endpoint-fccc`, `endpoint-ibx`, `endpoint-penndental` (UC01); `endpoint-dentaquest` (UC02a); `endpoint-south-congress-dental`, `endpoint-austin-oral-surgery` (UC02a, UC02b); `endpoint-commercial-dental-ppo` (UC02b); `endpoint-nemg`, `endpoint-cornell-scott`, `endpoint-connie`, `endpoint-benecare` (UC03); `endpoint-meridian-teledental`, `endpoint-barton-springs` (in-office interim FHIR server), `endpoint-uc04-commercial-payer` (UC04a); `endpoint-pediatric-fhir`, `endpoint-restorative-fhir`, `endpoint-dentaquest-tx` (UC07; FHIR only, WADO-RS deferred); `endpoint-dentaquest-tx-provider-access` (UC07 I2; DentaQuest's Provider Access API, a second address for the same plan). One FHIR/WADO-RS endpoint per participating organization, plus the plan's Provider Access address.

### Healthcare services - `durable/healthcare-services/`
| File | Entry | Used by |
|---|---|---|
| `hs-cornell-scott-pediatric-dental.json` | Plan-Net directory entry BeneCare returns for a HUSKY B pediatric dental provider (paired with `role-watson`) | UC03 |

### Insurance plans - `durable/insurance-plans/`
| File | Plan | Used by |
|---|---|---|
| `insplan-ibx-pc65ppo.json` | IBX Personal Choice 65 PPO (medical) | UC01 |
| `insplan-tx-medicaid-adult-dental.json` | Texas Medicaid Adult Dental | UC02a |
| `insplan-commercial-dental-ppo.json` | Commercial Dental PPO | UC02b |
| `insplan-ctdhp-huskyb.json` | HUSKY B (CT CHIP) dental — CTDHP, administered by BeneCare ASO, Gainwell payer | UC03 |
| `insplan-uc04-commercial-ppo.json` | Aetna Dental PPO — teledentistry + endodontic benefit, no PA | UC04a |

### Payer rules - `durable/payer-rules/` (`plan-definitions/`, `libraries/`, `questionnaires/`)
| Payer / rule | Files | Used by |
|---|---|---|
| IBX IMRT prior-auth (CRD + DTR) | `plandef-ibx-imrt-pa-rule`, `lib-ibx-imrt-pa-logic`, `questionnaire-ibx-imrt-pa-dtr` | UC01 |
| DentaQuest D7210 prior-auth (CRD + DTR) | `plandef-dentaquest-d7210-pa-rule`, `lib-dentaquest-d7210-pa-logic`, `questionnaire-dentaquest-d7210-pa-dtr` | UC02a |
| DentaQuest D3320 / D2950 / D2740 bundled prior-auth (CRD + DTR; synthetic policy; stub Library) | `plandef-dentaquest-d3320-d2950-d2740-pa-rule`, `lib-dentaquest-d3320-d2950-d2740-pa-logic`, `questionnaire-dentaquest-d3320-d2950-d2740-pa-dtr` | UC07 |
| Commercial no-PA determination (CRD only, no DTR) | `plandef-commercial-noauth-rule`, `lib-commercial-noauth-logic` | UC02b |
| CTDHP/HUSKY B D4341 SRP prior-auth (CRD + DTR) | `plandef-ctdhp-d4341-pa-rule`, `lib-ctdhp-d4341-pa-logic`, `questionnaire-ctdhp-d4341-pa-dtr` | UC03 (fires at the first dental visit, I3) |

### CDS Hooks discovery configs - `durable/cds-hooks/`
Not FHIR resources (flagged in-file). One `order-sign` service config per payer: `cds-hooks-discovery-ibx.json` (UC01), `cds-hooks-discovery-dentaquest.json` (UC02a; also carries the UC07 D3320 / D2950 / D2740 service), `cds-hooks-discovery-commercial.json` (UC02b), `cds-hooks-discovery-ctdhp.json` (UC03).

## Purpose-built index

| Use case | Folder | Story | Interactions built |
|---|---|---|---|
| **UC01** | [`purpose-built/uc01-medical-to-dental/`](purpose-built/uc01-medical-to-dental/) | Oral evaluation before radiation for tongue cancer (John Smith), Independence Blue Cross Medicare Advantage, with prior authorization for the radiation | I1-I4 |
| **UC02a** | [`purpose-built/uc02a-surgical-extraction/`](purpose-built/uc02a-surgical-extraction/) | TX Medicaid surgical extraction (Frank Castle), **with** prior auth | I1-I5 |
| **UC02b** | [`purpose-built/uc02b-commercial-implant/`](purpose-built/uc02b-commercial-implant/) | Commercial surgical extraction + immediate implant (Frank Castle), **no** prior auth | I1-I5 |
| **UC03** | [`purpose-built/uc03-pediatric-referral/`](purpose-built/uc03-pediatric-referral/) | Pediatric dental referral, Type 1 diabetes (Timothy Jones), CT HUSKY B via **Connie HIE**; covered referral (no PA at referral) but **D4341 PA runs in I3, between the two dental visits**, bitewings to the plan by ARex, no DICOM/HL7v2 | I1-I5 |
| **UC04a** | [`purpose-built/uc04a-teledentistry-commercial/`](purpose-built/uc04a-teledentistry-commercial/) | Commercial **teledentistry** referral, acute pulpitis (Sarah Okonkwo), Aetna Dental PPO; virtual origin, **no PA**, patient-submitted intraoral photos exchanged at I1 by ARex reference (a manifest of two entries); first radiograph at I3 (in-office-only, not exchanged) + root canal and composite restoration, closed-loop summary (I4), two-organization claims-sharing (I5) | I1-I5 |
| **UC07** | [`purpose-built/uc07-pediatric-rootcanal/`](purpose-built/uc07-pediatric-rootcanal/) | TX Medicaid pediatric dentist-to-general-dentist referral for root canal, build-up and crown on tooth #4 (Joe Castle), DentaQuest; radiographs as an **ARex manifest plus `ImagingStudy` pointers** (WADO-RS deferred); PA (CRD/DTR/PAS with an ARex manifest of the supporting documents) in I2; closed loop (summary, post-op radiograph by ARex, thank-you, referral closed) in I4 | I1, I2, I4 (I3 and I5 deferred) |
| **UC05** | [`purpose-built/uc05-sleep-apnea/`](purpose-built/uc05-sleep-apnea/) | Medical-to-dental oral appliance therapy for obstructive sleep apnea | I1-I4 |
| **UC08A** | [`purpose-built/uc08-kidney/`](purpose-built/uc08-kidney/) | Oral evaluation before kidney transplant (Angela Brooks), Humana Medicare Advantage | I2-I6 |

See [`durable/README.md`](durable/README.md) and [`purpose-built/README.md`](purpose-built/README.md) for tier-specific detail, and each use case's `interactions/README.md` for per-interaction resource lists.

## Naming note
UC01 practitioner/role files are named for their fictional identities - `pract-whitfield`/`role-whitfield`, `pract-nandakumar`/`role-nandakumar`, `pract-osei`/`role-osei`, `pract-bellweather`/`role-bellweather` - with filenames, resource `id`s, and every reference all in agreement. (Earlier revisions kept pre-v3.7 real surnames as the filenames/ids; that was resolved in v5.2, along with aligning the `given` names Marcus / Renata / Andrew that had lingered from before fictionalization.)
