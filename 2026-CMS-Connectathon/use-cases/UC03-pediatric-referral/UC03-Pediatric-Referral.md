# UC03: Dental Referral for a Child with Type 1 Diabetes — Connecticut HUSKY B

CMS Connectathon dental interoperability test dataset.

- Real organization names. Synthetic patient. Fictional practitioners. Every NPI is a test number from `npi/registry.json`, not the organization's own.
- Contains CDT codes, used with ADA permission solely for OHIA Connectathon testing. Descriptions are shorthand, not ADA nomenclature.
- The health plan's rule and questionnaire for scaling and root planing are test data.
- ⚠️ marks an unverified item. All are listed in Appendix 7.
- Clinical content needs clinician review before use.

---

## Table of Contents

- [Section I: Business Overview](#section-i-business-overview)
- [Section II: Narrative-to-Standards Mapping](#section-ii-narrative-to-standards-mapping)
- [Section III: Technical Overview](#section-iii-technical-overview)
- [Section IV: EDI Transactions](#section-iv-edi-transactions)
- [Appendix: Data](#appendix-data)
  - [Encounters](#0-encounters)
  - [Patient](#1-patient)
  - [Coverage](#2-coverage)
  - [Organizations](#3-organizations)
  - [Practitioners](#4-practitioners-fictional)
  - [Workflow Data](#5-workflow-data)
  - [Timeline](#6-timeline)
  - [Open Items](#7-open-items)

See also: [interactions](interactions/README.md), [companion guide](../../companion-guides/UC03-companion-guide.md), [readiness checklist](../../companion-guides/UC03-readiness-checklist.md).

---

## Section I: Business Overview

### Back story

Timothy Jones is a seven-year-old boy (DOB: 05/05/2019) ⚠️ with Type 1 diabetes (`ICD-10: E10.9`), diagnosed in an emergency department on February 28, 2025. He wears a continuous glucose monitor (CGM) and started an insulin pump, with insulin lispro, in early March 2026. His diabetes has been hard to manage since diagnosis; glucose has improved on the pump. An endocrinologist and a dietitian at the Yale Children's Diabetes Program follow him.

He has HUSKY B, Connecticut's Children's Health Insurance Program (CHIP), for medical and dental care. He has never seen a dentist.

### The use case

**Well-child visit, May 14, 2026.** Dr. Laura Smith, pediatrician at Northeast Medical Group, does an oral health assessment.

- Timothy has lost two teeth (both lower central incisors): one site remains edentulous; one adult tooth is partially erupted
- Timothy has complained of pain around the area of the missing teeth
- A significant amount of gingivitis is present on examination. Dr. Smith documents acute gingivitis, plaque-induced (`K05.00`)
- Timothy's household includes tobacco smoke exposure (`Z77.22`)

She does not probe the gums or take radiographs, and does not recognize how severe the disease is. She is concerned that without dental intervention the gingivitis will rapidly progress to periodontitis — a risk substantially elevated by Timothy's poorly controlled Type 1 diabetes, which impairs immune response and periodontal tissue healing. She flags the diabetes as an elevated periodontal risk factor and refers Timothy for a dental evaluation, routine priority. The insulin, from the personal health record app his family chose, travels with the referral.

BeneCare, which runs the dental network for HUSKY, lists Dr. David Watson in its directory: pediatric dentist, Cornell Scott-Hill Health Center. The referral goes to his practice through Connie, the state health information exchange (HIE). The first open appointment is three months away.

**Records, August 6.** Timothy's grandparents will bring him, and they know little of his history. A week before the visit, Dr. Smith's practice sends his records to Dr. Watson through Connie: diagnoses, insulin, devices, care team, and the May findings.

**First dental visit, August 13.** Dr. Watson does a comprehensive evaluation (`D0150`), a periodontal risk assessment and two bitewings (`D0272`).

| Area | Finding ⚠️ | Plan |
|---|---|---|
| Lower right quadrant | 4–5 mm pockets with bleeding; early attachment loss; bone loss at the first primary molar | Scaling and root planing (`D4341`) |
| Lower left quadrant | The same | Scaling and root planing (`D4341`) |
| Lower central incisors | One site remains edentulous; one adult tooth partially erupted | Monitor at recall |

Diagnosis: early-stage periodontitis (aggressive periodontitis, localized, slight), consistent with the accelerated periodontal disease trajectory associated with poorly controlled Type 1 diabetes. Given Timothy's age and dental development, this is a clinically significant finding. Aggressive, not chronic: chronic periodontitis is a slow adult disease, whereas the rapid breakdown seen here in a child with poorly controlled Type 1 diabetes is the aggressive pattern. The gingivitis seen in May was the visible part of it. Scaling and root planing is planned to remove supragingival and subgingival plaque and calculus. The hygienist gives oral hygiene education to Timothy and his grandmother, including proper brushing technique, floss instruction, and age-appropriate toothpaste guidance (`D1330`). Timothy is sent home with a toothbrush, toothpaste, and floss.

`D4341` needs prior authorization. Dr. Watson sends the request the same day with the risk assessment and the radiograph report. The plan retrieves the two images.

**Reports, August 13.** Dr. Watson sends two reports through Connie:

- To Dr. Smith: diagnosis, planned treatment, home care, recall. The referral closes.
- To the endocrinologist: diagnosis, and a recommendation to review HbA1c and glycemic control. Periodontitis exacerbates glycemic dysregulation, and poor glycemic control accelerates periodontal disease progression.

The practice bills the three completed services on August 14. The plan approves the scaling and root planing on September 2. The use case ends here. Timothy's treatment continues.

### Basis

⚠️ Summaries of search extracts, not quotations. Check each against the full text before external use.

| Source | Relevant to Timothy |
|---|---|
| [AAPD, Periodontal Conditions in Pediatric Dental Patients](https://www.aapd.org/globalassets/media/policies_guidelines/bp_periodontal.pdf) | Since 2017 "aggressive" and "chronic" periodontitis are one category, periodontitis, with a stage and grade. The dataset keeps the dentist's wording |
| [Consensus report, gingival and periodontal diseases in children and adolescents](https://pmc.ncbi.nlm.nih.gov/articles/PMC13331818/) | Gentle probing from about age 7 to 11, at the first permanent molars and certain incisors |
| [Localized aggressive periodontitis in primary dentition](https://pmc.ncbi.nlm.nih.gov/articles/PMC5906128/) | 33 children aged 5 to 12, mean 8.7 years. Most had the greatest bone loss at the first primary molars |
| [Connecticut Medicaid bulletin 2023-69](https://ctdhp.org/wp-content/uploads/2023/12/pb23_69.pdf) | Scaling and root planing is covered for treatable periodontal disease and needs prior authorization. `D4341` is per quadrant; `D4342` is for one to three teeth |

### Who does what in HUSKY dental

| Organization | Role |
|---|---|
| Connecticut Department of Social Services (DSS) | Sponsors the program |
| Gainwell Technologies | Fiscal agent. Checks eligibility, decides prior authorizations ⚠️, pays claims |
| Connecticut Dental Health Partnership (CTDHP) | The dental plan |
| BeneCare | Runs CTDHP for DSS: network, provider directory, referrals, prior authorization intake. Does not pay claims |
| Connie | State HIE. Routes the referral, records, prior authorization and reports |

---

## Section II: Narrative-to-Standards Mapping

Steps I1 through I5 are interactions in scope for testing.

| Step | What Happens | Standard | Key Transaction |
|---|---|---|---|
| | Dr. Smith's office checks eligibility | X12 | 270 / 271. Out of scope |
| I1 | Dr. Smith records the findings and flags the diabetes | US Core | `Encounter`, `Observation`, `Condition`, `Flag` |
| I1 | BeneCare's directory finds Dr. Watson | Da Vinci PDex Plan-Net | `HealthcareService`, `PractitionerRole` |
| I1 | Dr. Smith refers Timothy; Connie routes the referral | ODE / US Core | Transaction `Bundle`: `ODEMedicalToDentalReferral`, `ODEReferralTask`, clinical context |
| I1 | Dr. Watson's practice accepts and books | ODE | `Task` → `accepted`; `Appointment` |
| I1 | The family's app is notified | Subscriptions Backport | Subscription on `Task` status |
| I2 | Dr. Smith's practice sends the records through Connie | Da Vinci CDex / US Core | Collection `Bundle`; `Task`, `Provenance`, `AuditEvent` |
| I3 | Dr. Watson examines Timothy and takes bitewings | ODE / US Core | `Encounter`, `Observation`, `Condition`, `DiagnosticReport`, `Procedure` |
| I3 | Dr. Watson signs the order; the plan returns that prior authorization is required | Da Vinci CRD | CDS Hook (`order-sign`) |
| I3 | The questionnaire is completed from the record | Da Vinci DTR | `Questionnaire`, `QuestionnaireResponse` |
| I3 | The request goes to Gainwell; Gainwell retrieves the images; Gainwell approves | Da Vinci PAS / ARex | `Claim` (PA), ARex manifest, `ClaimResponse` |
| I4 | Dr. Watson reports to the pediatrician and the endocrinologist | Da Vinci CDex | `ClinicalImpression` × 2, `Flag`, `CarePlan` |
| I4 | The referral closes | ODE | `Task` → `completed`; then `ServiceRequest` → `completed` |
| I5 | Dr. Watson's practice prepares the claim data | FHIR | `ExplanationOfBenefit`, no profile |
| | Dr. Watson's practice bills Gainwell | X12 | 837D / 835. Out of scope |

---

## Section III: Technical Overview

### Implementation Guides

| Implementation Guide | Role |
|---|---|
| ODE (under development; HL7 PIE Work Group, PSS-2714) | Referral, `Task`, dental visit, documents and findings |
| US Core | Patient, conditions, medicine, encounters, procedures, coverage |
| Da Vinci CDex | Records and reports between providers, sent without a request. The `Task`s declare no CDex profile |
| Da Vinci PDex Plan-Net | Provider directory |
| Da Vinci CRD / DTR / PAS | Coverage requirements, questionnaire and prior authorization for scaling and root planing |
| Attachment Reference Exchange (ARex) | The two bitewings, from the dental practice to Gainwell |
| SMART App Launch | Authorization for the questionnaire app and the family's app (parent as proxy) |
| Subscriptions Backport | Status notifications |

### Key FHIR Resources

| Resource | Profile | Purpose |
|---|---|---|
| `ServiceRequest` (referral) | `ODEMedicalToDentalReferral` | The referral |
| `Task` (referral) | `ODEReferralTask` | Tracks the referral |
| `RelatedPerson` | None | Parent (guardian) and grandparent |
| `Condition` | US Core | Diabetes, gingivitis, tobacco smoke exposure |
| `Condition` (dental) | US Core | Periodontitis, as text |
| `Flag` | None | Diabetes raises periodontal risk (I1); periodontitis may worsen glycemic control (I4) |
| `MedicationRequest` | US Core | Insulin lispro, from the family's app, as text |
| `Device` | None | CGM and insulin pump, as text |
| `Bundle` (collection) | None | The records sent before the visit |
| `Observation` | US Core / `ODEObservation` | May assessment; periodontal findings; tooth development |
| `DiagnosticReport` | US Core (risk assessment) | Periodontal risk assessment; bitewings |
| `ServiceRequest` (treatment) | US Core | Order for scaling and root planing |
| `Questionnaire`, `QuestionnaireResponse` | None | The plan's documentation requirements |
| `Claim`, `ClaimResponse` | Da Vinci PAS | Prior authorization |
| `List`, `DocumentReference` (images) | ARex | Manifest and image references |
| `DocumentReference` (assessment) | US Core / `ODEReferralDocumentReference` | The May oral health assessment |
| `Encounter` | US Core; the dental visit also `ODEEncounter` | Well-child visit; dental visit |
| `Procedure` | US Core | The three completed services |
| `CareTeam` | US Core | Pediatrician, endocrinologist, dietitian |
| `Subscription` | Subscriptions Backport | Notifications to the parent |
| `Appointment`, `HealthcareService`, `Communication` | None | The visit; the directory entry; hygiene instruction |
| `ClinicalImpression`, `CarePlan` | None | The two reports and the plan |
| `Provenance`, `AuditEvent` | None; `Provenance` for the images: ARex | Author, and routing by Connie |
| `ExplanationOfBenefit` | None | Claim data for the completed services |

### Test Objectives

| Interaction | What is tested |
|---|---|
| I1 | A referral reaches a dental practice through a state HIE, with the diabetes risk, insulin and devices. |
| I2 | Medical records arrive as discrete data a week before the visit. |
| I3 | A CHIP dental prior authorization runs end to end, and the plan retrieves the radiographs by reference. |
| I4 | One dental visit produces two different reports, routed to two organizations at the same time. |
| I5 | The claim data has only the services that were done. |
| All | Notifications go to the parent, not to the child. |

Each interaction has its own write-up in [`interactions/`](interactions/README.md).

### Gaps Found

- No LOINC code describes a periodontal risk assessment score.
- The PAS value set for a requested service leaves out CDT codes. HL7's validator reports an error for each `D4341` line.
- Kept as text by choice: the oral health assessment, the tobacco smoke observation, the insulin and the two devices.

---

## Section IV: EDI Transactions

FHIR is additive to EDI. Claims move by X12 and are out of scope for this test. The prior authorization is a FHIR `Claim` through Da Vinci PAS, not a 278.

| X12 Transaction | Use | Note |
|---|---|---|
| 270 / 271 | Eligibility | Gainwell |
| 837D | Cornell Scott-Hill to Gainwell | CDT only. No diagnosis code |
| 835 | Remittance | Gainwell |

The well-child visit is billed to the medical benefit and is out of scope.

### CDT Codes

| CDT | Description | Use | HUSKY B |
|---|---|---|---|
| `D0150` | Comprehensive oral evaluation | August 13 | Covered ⚠️ |
| `D0272` | Two bitewings | August 13 | Not checked ⚠️ |
| `D1330` | Oral hygiene instructions | August 13 | Covered ⚠️ |
| `D4341` | Scaling and root planing, four or more teeth per quadrant | Ordered, two quadrants. Not done or billed here | Prior authorization required |

---

## Appendix: Data

### 0. Encounters

| # | Date | Day | Encounter | Location |
|---|---|---|---|---|
| 1 | 2026-05-14 | Thu | Well-child visit; dental referral | Northeast Medical Group |
| 2 | 2026-08-13 | Thu | First dental visit | Cornell Scott-Hill |

### 1. Patient

| Element | Value |
|---|---|
| Name | Timothy Jones |
| Date of birth | 2019-05-05 |
| Sex | Male |
| Chart number (Northeast Medical Group) | `YNHH-MRN-20190505-TJ` |
| Chart number (Cornell Scott-Hill) | `PDENT-CT-2026-0028` |
| Parent's phone / email | (203) 555-0174 / jones.family.ct@example.com |
| Address | 214 Elm Street, Apt 4, New Haven, CT 06510 |
| Language | English |
| Guardian | Parent, name withheld. Receives the notifications |
| Brought to the dental visit by | Grandparents, names withheld |

**Conditions**

| Condition | Code | Recorded by |
|---|---|---|
| Type 1 diabetes, 2025-02-28 | `E10.9` ⚠️ | Diagnosed in an emergency department |
| Gingivitis, acute, plaque-induced, 2026-05-14 | `K05.00` ⚠️ | Dr. Smith |
| Tobacco smoke exposure at home, 2026-05-14 | `Z77.22` | Dr. Smith |
| Aggressive periodontitis, localized, slight, 2026-08-13 | Text | Dr. Watson |

**Medicine, from the family's app:** insulin lispro by pump, started about 2026-03-02. Text only.

**Devices:** CGM; insulin pump. Text only.

### 2. Coverage

| Element | Value |
|---|---|
| Program | HUSKY B (Connecticut CHIP) |
| Dental plan | CTDHP, run by BeneCare |
| Payer on the coverage | Gainwell Technologies |
| Member ID | `CT-MCD-HB-0082341` |
| Relationship | Child |
| Period | 2026-01-01 to 2026-12-31 |

### 3. Organizations

| Element | Northeast Medical Group – Pediatrics (referring) | Cornell Scott-Hill Health Center (rendering) | Yale Children's Diabetes Program |
|---|---|---|---|
| NPI (test) | 2900000052 | 2900000060 | 2900000086 |
| Address | 20 York Street, New Haven, CT 06510 | 428 Columbus Avenue, New Haven, CT 06519 | New Haven, CT |
| Phone | (203) 555-0220 | (203) 555-0188 | None |
| System | Epic, with Care Everywhere | Dental system, interim FHIR server | Not specified |
| Role | Refers; sends the records; receives a report | Examines, requests authorization, reports, bills | Receives a report |

Northeast Medical Group is part of Yale New Haven Health. Connie, BeneCare, CTDHP and Gainwell are described under [Who does what](#who-does-what-in-husky-dental).

| FHIR endpoint (hypothetical) | Address |
|---|---|
| Connie | `https://connie.example.org/fhir/r4` |
| Northeast Medical Group | `https://nemg.example.org/fhir/r4` |
| Cornell Scott-Hill | `https://cornellscott.example.org/fhir/r4` |
| BeneCare | `https://benecare.example.org/fhir/r4` |
| Gainwell | `https://gainwell.example.org/fhir/r4`. No `Endpoint` file |
| Yale Children's Diabetes Program | `https://pedendo.example.org/fhir/r4`. No `Endpoint` file |

### 4. Practitioners (fictional)

| Name | Role | Organization | Test NPI | Taxonomy |
|---|---|---|---|---|
| Laura Smith, MD | Pediatrician; referring | Northeast Medical Group | 2100000076 | `208000000X` |
| David Watson, DDS | Pediatric dentist; rendering | Cornell Scott-Hill | 2100000084 | `1223P0221X` |
| Not named | Pediatric endocrinologist | Yale Children's Diabetes Program | 2100000092 | `2080P0205X` |
| Not named | Registered dietitian | Yale Children's Diabetes Program | None | None |
| Not named | Dental hygienist | Cornell Scott-Hill | None | None |

### 5. Workflow Data

**Referral (I1)**

| Element | Value |
|---|---|
| Identifier | `urn:ohia:referral-id` \| `REF-2026-UC03-001` |
| Status / intent / priority | active / order / routine |
| Code | Text: "Pediatric dental evaluation — gingivitis, tooth loss, and diabetes-related periodontal risk assessment; establish a dental home" |
| Reason codes | `K05.00`, `E10.9` |
| Description | Seven-year-old male with Type 1 diabetes (E10.9), poorly controlled at time of referral, presenting with acute gingivitis (K05.00) at well-child exam. Household tobacco smoke exposure (Z77.22). No dental home established. Diabetes significantly elevates risk of rapid periodontitis progression. Recommend comprehensive pediatric dental evaluation and periodontal risk assessment. Medical records including diabetes management status, medications, devices, and care team to be transmitted via Connie prior to appointment. Patient will be accompanied by grandparents at dental visit — limited caregiver medical history knowledge reinforces need for pre-encounter record delivery. |
| Requester / performer | Dr. Smith / Dr. Watson |
| Authored | 2026-05-14 |
| Appointment | 2026-08-13, 09:00, booked 2026-05-19 ⚠️ |
| Sent with it | Diabetes flag, insulin, CGM, pump, oral health assessment, coverage |

**Records (I2)**

| Element | Value |
|---|---|
| Sent / received | 2026-08-06, 08:00 / 08:05 |
| Content | Patient, three conditions, insulin, two devices, care team, oral health assessment, diabetes flag, well-child visit |

**Dental findings (I3, 2026-08-13)** ⚠️

| Finding | Detail |
|---|---|
| Probing | 4–5 mm pockets with bleeding, lower right and lower left posterior; early attachment loss |
| Bitewings | Bone loss at the lower right and lower left first primary molars. No bone loss at the other teeth shown |
| Teeth | Mixed dentition — primary and partially erupted permanent teeth present. One lower central incisor site remains edentulous; one permanent lower central incisor partially erupted |

**Prior authorization (I3)**

| Element | Value |
|---|---|
| Order | `SRP-2026-UC03-001`: `D4341`, lower right and lower left quadrants |
| Submitted | 2026-08-13, 10:00, by Cornell Scott-Hill |
| Attachments | Completed questionnaire, periodontal risk assessment, bitewing report, ARex manifest for two images (available until 2026-09-12) |
| Decision | Approved, 2026-09-02. `CT-HUSKYB-PA-2026-00318`, valid 2026-09-02 to 2026-12-02 |

**Reports (I4, 2026-08-13)** ⚠️

| Element | To Dr. Smith | To the endocrinologist |
|---|---|---|
| Diagnosis | Aggressive periodontitis, localized, slight | The same, with Type 1 diabetes |
| Planned | Scaling and root planing, two quadrants; authorization requested | The same |
| Request | Reinforce oral hygiene at medical visits. Periodontal disease and glycemic control are bidirectionally linked — coordination with endocrinologist recommended | Review HbA1c trend in context of periodontitis diagnosis. Advise family on oral-systemic connection — improved glycemic control supports periodontal healing. No HbA1c was in the records received |
| Also | Six-month dental recall with periodontal reassessment; monitor the partially erupted lower central incisor | New flag: periodontitis-glycemic dysregulation risk — recommend HbA1c review and diabetes management reassessment. Periodontitis also exacerbates glycemic dysregulation and may complicate insulin management. Coordinate recall with dental provider at six months |

**Claim data (I5)**

| Date | CDT | Service |
|---|---|---|
| 2026-08-13 | `D0150` | Comprehensive oral evaluation |
| 2026-08-13 | `D0272` | Two bitewings |
| 2026-08-13 | `D1330` | Oral hygiene instructions |

### 6. Timeline

| Date | Day | Time | Event | Step | Transaction |
|---|---|---|---|---|---|
| 2025-02-28 | Fri | | Type 1 diabetes diagnosed | Back story | |
| About 2026-03-02 | | | Insulin pump started | Back story | |
| 2026-05-14 | Thu | | Well-child visit | I1 | |
| 2026-05-14 | Thu | 09:40 | Referral sent through Connie | I1 | Transaction `Bundle` |
| 2026-05-19 | Tue | 10:00 | Dr. Watson's practice accepts and books | I1 | `Task` → `accepted`; `Appointment` |
| 2026-08-06 | Thu | 08:00 | Records sent through Connie | I2 | Collection `Bundle` |
| 2026-08-13 | Thu | 09:00 | First dental visit | I3 | `Task` → `in-progress` (09:05) |
| 2026-08-13 | Thu | 09:20 | Bitewings | I3 | `DiagnosticReport` |
| 2026-08-13 | Thu | 09:30 | Scaling and root planing ordered; coverage requirements returned | I3 | CRD |
| 2026-08-13 | Thu | 09:50 | Questionnaire completed | I3 | DTR |
| 2026-08-13 | Thu | 10:00 | Prior authorization requested | I3 | PAS `Claim`; ARex |
| 2026-08-13 | Thu | 11:00 | Two reports sent through Connie | I4 | `ClinicalImpression` × 2 |
| 2026-08-13 | Thu | 11:07 | Referral closes | I4 | `Task` → `completed` |
| 2026-08-14 | Fri | | Claim data prepared | I5 | `ExplanationOfBenefit` |
| 2026-09-02 | Wed | 14:00 | Prior authorization approved | I3 | `ClaimResponse` |

### 7. Open Items

The conditions, the diagnosis and the prior authorization come from a dentist's case.

**Clinical review: dentistry**

- Timothy's age, and all dates
- What the bitewings show, and whether other radiographs are needed
- 4–5 mm pockets, and whether to probe at age seven, with both baby and adult teeth
- `D4341` (four or more teeth in a quadrant) when bone loss shows at one tooth in each. `D4342` is for one to three teeth
- Recall in six months, with active disease
- "Aggressive" as the diagnosis word; the current classification uses a stage and grade
- The wording of both reports

**Clinical review: medicine**

- `E10.9` (without complications). ICD-10-CM also has `E10.65` (with hyperglycemia) and `E10.630` (with periodontal disease)
- `K05.00` is acute gingivitis. Chronic is `K05.10`
- Routine priority for the referral
- What the endocrinologist needs from the report

**Verify**

- Each source in [Basis](#basis) against its full text
- HUSKY B coverage of `D0150`, `D0272` and `D1330`
- Gainwell, not BeneCare, decides dental prior authorizations. An earlier version cited the CTDHP provider manual and the HUSKY Health provider guide, without links
- Place of service `50` (Federally Qualified Health Center) for Cornell Scott-Hill
- How long HUSKY dental takes to review a prior authorization
- Booking date, May 19, and the wording of the three notifications

---

*Test and validation dataset for the Oral Health Data Exchange (ODE) Implementation Guide, under development through HL7 and sponsored by the PIE Work Group (PSS-2714). For connectathon and interoperability testing only.*
