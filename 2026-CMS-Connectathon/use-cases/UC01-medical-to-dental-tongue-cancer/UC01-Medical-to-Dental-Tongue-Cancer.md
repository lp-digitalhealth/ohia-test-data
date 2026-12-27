# UC01: Oral Evaluation Before Radiation for Tongue Cancer — Independence Blue Cross Medicare Advantage

CMS Connectathon dental interoperability test dataset.

- Real organization names. Synthetic patient. Fictional practitioners. Every NPI is a test number from `npi/registry.json`, not the organization's own.
- Contains CDT codes, used with ADA permission solely for OHIA Connectathon testing. Descriptions are shorthand, not ADA nomenclature.
- The health plan's rule that a dentist's consultation is needed before approval is a test rule. It is not a published Independence Blue Cross policy.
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

See also: [interactions](interactions/README.md), [companion guide](../../companion-guides/UC01-companion-guide.md), [readiness checklist](../../companion-guides/UC01-readiness-checklist.md).

---

## Section I: Business Overview

### Back story

John Smith is a 63-year-old man (DOB: 11/14/1962) with hypertension (`ICD-10: I10`) and hyperlipidemia (`E78.5`). He is a former smoker (`Z87.891`). ⚠️ He has an Independence Blue Cross (IBX) Medicare Advantage plan and no dental plan.

This is already in his record:

1. His PCP finds a non-healing ulcer on the right lateral tongue and a right neck mass, and refers him to a specialist. ⚠️
2. Biopsy shows squamous cell carcinoma, lateral border of the tongue (`C02.1`).
3. Imaging shows several right neck nodes (`C77.0`), none over 6 cm, and no distant metastasis. Stage IVA: T3 N2b M0. ⚠️
4. The tumor board at Fox Chase Cancer Center offers surgery, or radiation with chemotherapy. John declines surgery to preserve speech and swallowing. He chooses radiation with chemotherapy.

### The use case

Dr. Marcus Whitfield, radiation oncologist, consults clinical guidelines ([Basis](#basis)). They support radiation with chemotherapy when surgery is not done, and call for a dental evaluation before radiation to the head and neck. He orders intensity-modulated radiation therapy (IMRT), 70 Gy in 35 fractions, with concurrent cisplatin. ⚠️

His back office checks John's eligibility and coverage requirements. IBX requires a prior authorization for IMRT. The documentation questionnaire shows that a dentist's consultation is required before IBX will approve it.

Dr. Whitfield refers John to Dr. Andrew Bellweather, oral medicine, at Penn Dental Medicine. The referral arrives with his diagnosis, stage, treatment plan and penicillin allergy. His medicines (lisinopril, atorvastatin, and oxycodone with acetaminophen) come from the personal health record app of his choice and travel with the referral. Referrals to medical oncology, audiology, nutrition, and speech and swallowing therapy go out the same day and are not followed here.

Dr. Bellweather examines John three days later (`D0150`) and takes radiographs (`D0220`, `D0230`, `D0330`). John has had no dental care for several years. ⚠️

| Tooth | Finding ⚠️ | Plan ⚠️ |
|---|---|---|
| #4 | Deep caries, periapical infection; non-restorable | Extract |
| #30 | Advanced periodontitis with bone loss | Depends on the radiation dose |
| #17 | Full bony impaction; no symptoms, no pathology | Leave in place, monitor |

He asks Fox Chase for the expected dose at #30. Dr. Priya Nandakumar, medical physicist, returns 52 Gy the next day. The guideline advises against extraction where the jaw has received 50 Gy or more. With a poor prognosis and a high expected dose, #30 is extracted before radiation.

Dr. Bellweather extracts #4 and #30 (`D7210` × 2) and avoids penicillin-class antibiotics. John is taught daily oral care. Fox Chase makes the mask and takes the planning CT a week later.

Two weeks after the extractions, both sites are healed, with no infection and no exposed bone. Dr. Bellweather sends the oral evaluation report to Dr. Whitfield as structured data. The report gives findings, treatment and healing. The decision to start radiation is Dr. Whitfield's.

Dr. Whitfield's office completes the questionnaire and submits the prior authorization to IBX as a standard request, with the oral evaluation report attached. IBX approves it six days later. John sees the approval in his app. Radiation and chemotherapy start on August 10.

Penn Dental bills the exam and extractions to IBX's medical benefit.

### Basis

⚠️ Summaries, not quotations. Check each against the full text before external use.

| Guideline | Relevant to John |
|---|---|
| [NCCN Head and Neck Cancers, version 1.2026](https://www.nccn.org/guidelines) | Surgery is preferred for locally advanced oral cavity cancer. Radiation with or without systemic therapy may be equivalent or preferable for some patients with resectable tumors. A dental evaluation before radiation decides which teeth to extract; extractions at least two weeks before |
| [ASCO, management of the neck, 2019](https://ascopubs.org/doi/10.1200/JCO.18.01921) | The panel favors surgery for resectable oral cavity cancer. No neck dissection if imaging at 12 weeks or later after chemoradiation shows the nodes have resolved |
| [ISOO-MASCC-ASCO, osteoradionecrosis, 2024](https://ascopubs.org/doi/10.1200/JCO.23.02750) | A dentist evaluates the patient as early as possible before radiation. The radiation oncologist provides the treatment volume, expected jaw dose and start date. Extract teeth with a poor prognosis in the field; allow two weeks to heal unless that compromises cancer control. Avoid extraction where the jaw has received 50 Gy or more |
| [NCI PDQ, oral complications](https://www.ncbi.nlm.nih.gov/books/NBK65881.5/) | Extract teeth with a poor prognosis in high-dose fields before radiation. Allow at least 7 to 14 days to heal |
| [AAOM, dental evaluation before head and neck radiation](https://www.aaom.com/clinical-practice-statement--dental-evaluation-prior-to-head-and-neck-radiotherapy-with-or-without-chemotherapy) | Dental care before high-dose radiation may reduce oral complications |

CMS pays for a dental exam and treatment before radiation or chemotherapy for head and neck cancer when the medical and dental providers coordinate care and it is documented.

---

## Section II: Narrative-to-Standards Mapping

Steps I1 through I4 are interactions in scope for testing. Steps 5 and 6 are out of scope.

| Step | What Happens | Standard | Key Transaction |
|---|---|---|---|
| | Dr. Whitfield's office checks eligibility | X12 | 270 / 271. Out of scope |
| I1 | Dr. Whitfield signs the IMRT order; IBX returns that prior authorization and documentation are required | Da Vinci CRD | CDS Hook (`order-sign`) |
| I1 | The questionnaire opens, fills from the record, and leaves the dental item unanswered | Da Vinci DTR | `Questionnaire`, `QuestionnaireResponse` |
| I1 | Dr. Whitfield refers John to Penn Dental | ODE / US Core | Transaction `Bundle`: `ODEMedicalToDentalReferral`, `ODEReferralTask`, clinical context |
| I1 | Penn Dental accepts and schedules | ODE | `Task` → `accepted` |
| I1 | John's app is notified | Subscriptions Backport | Subscription on `Task` status |
| I2 | Dr. Bellweather examines John and takes radiographs | ODE / US Core | `Encounter`, `Procedure`, `Condition`, `DiagnosticReport` |
| I2 | Dr. Bellweather asks for the expected dose at #30; Fox Chase returns it | ODE | Note on the referral `Task`; `Observation` |
| I3 | Dr. Bellweather extracts #4 and #30 | ODE / US Core | `Procedure`; `Task` → `in-progress` |
| I3 | Dr. Bellweather sends the oral evaluation report | ODE | `DiagnosticReport` on `Task.output`; `Task` → `completed` |
| I3 | Dr. Whitfield's office closes the referral | ODE | `ServiceRequest` → `completed` |
| I4 | Dr. Whitfield's office completes the questionnaire and submits the prior authorization with the oral evaluation report | Da Vinci DTR / PAS | `QuestionnaireResponse`; `Claim` (PA) with attachments |
| I4 | IBX approves | Da Vinci PAS | `ClaimResponse` |
| I4 | John sees the approval in his app | Da Vinci PDex | `ExplanationOfBenefit` (`use = preauthorization`) |
| 5 | Penn Dental bills the medical plan | X12 | Out of scope |
| 6 | Fox Chase bills the medical plan | X12 | Out of scope |

---

## Section III: Technical Overview

### Implementation Guides

| Implementation Guide | Role |
|---|---|
| Da Vinci CRD / DTR / PAS | Coverage requirements, questionnaire and prior authorization for IMRT |
| Da Vinci CDex | For a payer that takes attachments apart from the request (`$submit-attachment`) |
| Da Vinci PDex | Shows John the prior authorization decision |
| ODE (under development; HL7 PIE Work Group, PSS-2714) | Referral, Task, dental findings and procedures, oral evaluation report |
| US Core | Patient, conditions, medicines, allergy, radiographs, coverage |
| SMART App Launch | Authorization for the questionnaire app and John's app |
| Subscriptions Backport | Status notifications |

### Key FHIR Resources

| Resource | Profile | Purpose |
|---|---|---|
| `ServiceRequest` (IMRT) | US Core | The order that triggers the coverage check |
| `ServiceRequest` (referral) | `ODEMedicalToDentalReferral` | The referral |
| `Task` | `ODEReferralTask` | Tracks the referral and the open dental item through the oral evaluation report |
| `Condition` | US Core | Cancer with stage, neck nodes, hypertension, hyperlipidemia, cancer pain |
| `Condition` (dental) | US Core / ODE | Dental findings, as text |
| `DocumentReference` | US Core | Pathology, imaging and tumor board note; the report as sent to IBX |
| `Observation` | US Core | Stage |
| `DiagnosticReport` (radiographs) | US Core | Periapical and panoramic radiographs |
| `MedicationRequest`, `List` | US Core, `ODEMedicationList` | Medicines from John's app |
| `AllergyIntolerance` | US Core | Penicillin |
| `Observation` | None | Expected dose at #30. No LOINC code exists |
| `Procedure` | US Core | Oral evaluation, extractions |
| `DiagnosticReport` | `ODEOralEvaluationReport` | The oral evaluation report |
| `Questionnaire`, `QuestionnaireResponse` | Da Vinci DTR | IBX's documentation requirements |
| `Claim` (PA), `ClaimResponse` | Da Vinci PAS | Prior authorization |
| `ExplanationOfBenefit` | Da Vinci PDex | The decision, in John's app |

### Test Objectives

| Interaction | What is tested |
|---|---|
| I1 | IBX returns the prior authorization requirement at order signing, and the questionnaire shows the dental consultation as the open item. |
| I1 | Penn Dental receives a referral from an unaffiliated cancer center, with John's medicines from his app. |
| I2 | Fox Chase returns a radiation dose for one tooth as data. |
| I3 | Dr. Whitfield's office receives the oral evaluation report as structured data and closes the referral. |
| I4 | The report answers the open item without re-entry, and IBX approves the request with the report attached. |

Each interaction has its own write-up in [`interactions/`](interactions/README.md).

### Gaps Found

- No LOINC code describes the radiation dose at a tooth.
- `ODEMedicalToDentalReferral` expects a CPT or HCPCS code. No such code describes an oral evaluation before radiation.

---

## Section IV: EDI Transactions

FHIR is additive to EDI. Claims move by X12 and are out of scope for this test. The prior authorization is a FHIR `Claim` through Da Vinci PAS, not a 278.

| X12 Transaction | Use | Note |
|---|---|---|
| 270 / 271 | Eligibility | Medical benefit |
| Professional or dental claim ⚠️ | Penn Dental to the medical benefit (step 5) | Payer ID 54704; KX; ICD-10 |
| Professional or facility claim ⚠️ | Fox Chase to the medical benefit (step 6) | Payer ID 54704 |
| 835 | Remittance | One per claim |

### CDT Codes

| CDT | Description | Use | Site | CPT cross-code |
|---|---|---|---|---|
| `D0150` | Comprehensive oral evaluation ⚠️ | Oral evaluation | None | None confirmed |
| `D0220` | Periapical radiograph, first | Oral evaluation | #4 | `70300` ⚠️ |
| `D0230` | Periapical radiograph, each additional | Oral evaluation | #30 | None confirmed |
| `D0330` | Panoramic radiograph | Oral evaluation | None | None confirmed |
| `D7210` | Surgical extraction | Teeth #4 and #30 | Tooth | `41899`, by report ⚠️ |

Whether IBX accepts CDT codes on a medical claim is an open question. The claim carries the cancer diagnosis (`C02.1`). Dental findings are text.

### CPT Codes on the IMRT Order

| CPT | Description |
|---|---|
| `77301` | IMRT plan |
| `77338` | IMRT device design and construction |

Treatment delivery codes changed on January 1, 2026: `77385` and `77386` were deleted. The delivery code for this course is not confirmed. ⚠️

### LOINC Codes

| LOINC | Description |
|---|---|
| `62443-7` | Periapical radiograph |
| `24828-6` | Panoramic radiograph |
| `21908-9` | Clinical stage group |
| `21905-5` | Clinical T |
| `21906-3` | Clinical N |
| `21907-1` | Clinical M |

---

## Appendix: Data

### 0. Encounters

| # | Date | Day | Encounter | Location |
|---|---|---|---|---|
| 1 | 2026-07-06 | Mon | Radiation oncology visit; IMRT order and dental referral | Fox Chase |
| 2 | 2026-07-09 | Thu | Oral evaluation and radiographs | Penn Dental |
| 3 | 2026-07-14 | Tue | Extractions #4 and #30 | Penn Dental |
| 4 | 2026-07-21 | Tue | Mask and planning CT | Fox Chase |
| 5 | 2026-07-28 | Tue | Healing check; report | Penn Dental |
| 6 | 2026-08-10 | Mon | Radiation and chemotherapy start | Fox Chase |

Six encounters, all ambulatory. The back story visits and the 2026-07-10 dose return are not encounters.

### 1. Patient

| Element | Value |
|---|---|
| Name | John Smith |
| Date of birth | 1962-11-14 |
| Sex | Male |
| Chart number (Fox Chase) | `JS-2026-4582` |
| Medicare Beneficiary Identifier | None in the data |
| Phone | (215) 555-0147 |
| Address | 1847 Spruce Street, Apt 3B, Philadelphia, PA 19103 |
| Marital status / Language | Married / English |
| Race / Ethnicity | Asked, declined to answer |

**Conditions**

| Condition | ICD-10-CM |
|---|---|
| Squamous cell carcinoma, right lateral border of tongue, T3 N2b M0, stage IVA ⚠️ | `C02.1` |
| Metastatic right neck nodes ⚠️ | `C77.0` |
| Cancer pain | `G89.3` |
| Hypertension | `I10` |
| Hyperlipidemia | `E78.5` |
| Former smoker ⚠️ | `Z87.891` |

Penicillin allergy: hives, moderate.

**Medicines, from John's app**

| Medicine | RxNorm |
|---|---|
| Lisinopril 10 mg daily | `314076` |
| Atorvastatin 20 mg daily | `617310` |
| Oxycodone 5 mg with acetaminophen 325 mg every 6 hours as needed | `1049221` |

### 2. Coverage

| Element | Value |
|---|---|
| Payer | Independence Blue Cross |
| Plan | Personal Choice 65 PPO (Medicare Advantage, H3909) |
| Member ID | `H1234567800` |
| Policy / Group | 3909-101167 / 847560 |
| Relationship | Self |
| Period | 2026-01-01 to 2026-12-31 |
| Dental plan | None |

| Service | Prior authorization (test rule) |
|---|---|
| IMRT | Required, with a dentist's consultation |
| Extraction | Not required |
| Radiographs | Not required |

| Cost sharing | Value |
|---|---|
| Medical deductible | $250 |
| Specialist visit | $50 |
| Diagnostic imaging | $0 |
| Surgical services | 20% after deductible |
| Out-of-pocket maximum | $6,700 |

### 3. Organizations

| Element | Fox Chase Cancer Center (referring) | Penn Dental Medicine (rendering) |
|---|---|---|
| Legal name | Fox Chase Cancer Center Medical Group, Inc | Penn Dental Medicine |
| NPI (test) | 2900000011 | 2900000029 |
| Address | 333 Cottman Avenue, Philadelphia, PA 19111 | 240 South 40th Street, Philadelphia, PA 19104 |
| Phone | (215) 555-0150 | (215) 555-0155 |
| System | Oracle Health (Cerner) | Eaglesoft, interim FHIR server |
| Role | Orders IMRT; sends the referral; receives the oral evaluation report; requests the prior authorization | Examines, treats, reports |

| Element | Independence Blue Cross (payer) |
|---|---|
| Payer ID | 54704 |
| Address | 1901 Market Street, Philadelphia, PA 19103 |
| FHIR endpoint (hypothetical) | `https://ibx.example.org/fhir/r4` |

### 4. Practitioners (fictional)

| Name | Role | Organization | Test NPI | Taxonomy |
|---|---|---|---|---|
| Marcus Whitfield, MD | Radiation oncologist; referring | Fox Chase | 2100000019 | `2085R0001X` |
| Renata Osei, MD, FACS | Surgical oncologist; tumor board | Fox Chase | 2100000027 | `2086X0206X` |
| Priya Nandakumar, MS, FACMP | Medical physicist; returns the dose | Fox Chase | 2100000043 | None |
| Andrew Bellweather, DMD, MMSc | Oral medicine; rendering | Penn Dental | 2100000035 | `125Q00000X` |
| Nora Feldstrand, MD ⚠️ | PCP; back story | Schuylkill Bend Family Medicine (synthetic) | 2100000266 | `207Q00000X` |
| Idris Calloway, MD ⚠️ | Otolaryngologist who takes the biopsy; back story | Fox Chase | 2100000274 | `207Y00000X` |

### 5. Workflow Data

**Coverage requirements (I1)**

| Element | Value |
|---|---|
| Date | 2026-07-06 |
| From / to | Dr. Whitfield's office / IBX |
| Result | Prior authorization required for IMRT; documentation required |

| Questionnaire item | Answered from | 2026-07-06 |
|---|---|---|
| Diagnosis and stage | Record | Complete |
| Treatment site, total dose, fractions | IMRT order | Complete |
| Ordering physician and facility | Record | Complete |
| Dentist's consultation | Oral evaluation report | **Open** |

**IMRT order (I1)**

| Element | Value |
|---|---|
| Intent / priority | order / urgent |
| Code | `77301`, `77338` |
| Dose ⚠️ | 70 Gy in 35 fractions, five days a week |
| Concurrent therapy ⚠️ | Cisplatin |
| Planned start | 2026-08-10 |

**Referral (I1)**

| Element | Value |
|---|---|
| Identifier | `urn:ohia:referral-id` \| `REF-2026-UC01-001` |
| Status / intent | active / order |
| Code | Text: "Oral evaluation before radiation to the head and neck" |
| Reason codes | `C02.1`, `Z01.818` |
| Requester | Dr. Whitfield |
| Performer | Dr. Bellweather |
| Authored | 2026-07-06 |
| To be seen by | 2026-07-27, two weeks before the planned start ⚠️ |
| Sent with it | Diagnosis and stage, treatment area, planned start date, medicines, allergy |

**Dose request (I2)**

| Element | Value |
|---|---|
| Mechanism | Note on the referral `Task` |
| From / to | Dr. Bellweather / Dr. Nandakumar |
| Requested | 2026-07-09 |
| Answered | 2026-07-10 |
| Result | 52 Gy expected at tooth #30. Estimate before the planning CT ⚠️ |

**Dental findings (2026-07-09)** ⚠️

| Finding | Detail |
|---|---|
| Tooth #4, upper right second premolar | Deep caries, periapical infection; non-restorable |
| Tooth #30, lower right first molar | Advanced periodontitis with bone loss; poor prognosis |
| Tooth #17, lower left third molar | Full bony impaction; no symptoms, no pathology |
| Other teeth | None need extraction before radiation |

Universal tooth numbering.

**Procedures**

| Date | CDT | Procedure | Site |
|---|---|---|---|
| 2026-07-09 | `D0150` | Comprehensive oral evaluation ⚠️ | — |
| 2026-07-14 | `D7210` | Surgical extraction | Tooth 4 |
| 2026-07-14 | `D7210` | Surgical extraction | Tooth 30 |

**Oral evaluation report (I3, `DiagnosticReport`)** ⚠️

| Element | Value |
|---|---|
| Date | 2026-07-28 |
| Author | Dr. Bellweather |
| Code | Text: "Oral evaluation report before head and neck radiation" |
| Findings | As above. 52 Gy expected at #30 |
| Treatment | #4 and #30 extracted 2026-07-14 |
| Healing | Both sites closed. No infection. No exposed bone |
| Left in place | #17, asymptomatic full bony impaction |
| Follow-up | Dental visits during and after radiation. Avoid extractions in the high-dose area |
| Delivery | To Dr. Whitfield, on `Task.output` of `REF-2026-UC01-001`; `Task` → `completed` |

**Prior authorization (I4)**

| Element | Value |
|---|---|
| Submitted | 2026-07-29, by Dr. Whitfield's office |
| Priority | Standard. Decision due in 7 calendar days, by 2026-08-05 |
| Diagnosis | `C02.1`, stage IVA |
| Service | `77301`, `77338` ⚠️ |
| Attachments | Oral evaluation report, completed questionnaire, pathology, imaging, tumor board note |
| Decision | Approved, 2026-08-04. `IBX-PA-20260804-001`, valid through 2027-02-04 |

### 6. Timeline

| Date | Day | Time | Event | Step | Transaction |
|---|---|---|---|---|---|
| June 2026 | | | PCP visit, biopsy, imaging, tumor board, John's choice | Back story | |
| 2026-07-06 | Mon | 09:00 | Radiation oncology visit | | |
| 2026-07-06 | Mon | 09:30 | Eligibility checked | | 270 / 271 |
| 2026-07-06 | Mon | 09:40 | IMRT order signed; coverage requirements returned | I1 | CRD |
| 2026-07-06 | Mon | 09:50 | Questionnaire opened; dental item open | I1 | DTR |
| 2026-07-06 | Mon | 10:30 | Dental referral sent | I1 | Transaction `Bundle` |
| 2026-07-07 | Tue | 08:00 | Penn Dental accepts and schedules | I1 | `Task` → `accepted` |
| 2026-07-09 | Thu | 14:00 | Oral evaluation and radiographs | I2 | |
| 2026-07-09 | Thu | 15:30 | Dose requested at #30 | I2 | Note |
| 2026-07-10 | Fri | 11:00 | Dose returned: 52 Gy | I2 | `Observation` |
| 2026-07-14 | Tue | 10:00 | Extractions #4 and #30 | I3 | `Task` → `in-progress` |
| 2026-07-21 | Tue | 10:00 | Mask and planning CT | | |
| 2026-07-28 | Tue | 10:00 | Healing check | I3 | |
| 2026-07-28 | Tue | 11:30 | Oral evaluation report sent to Dr. Whitfield | I3 | `DiagnosticReport`; `Task` → `completed` |
| 2026-07-28 | Tue | 11:35 | Dr. Whitfield's office closes the referral | I3 | `ServiceRequest` → `completed` |
| 2026-07-29 | Wed | 09:00 | Prior authorization submitted with the oral evaluation report | I4 | PAS `Claim` |
| 2026-08-04 | Tue | 13:00 | Prior authorization approved | I4 | `ClaimResponse` |
| 2026-08-10 | Mon | 08:00 | Radiation and chemotherapy start, 27 days after the extractions | | |
| 2026-09-28 | Mon | | Last of 35 fractions; none on Labor Day | | |
| Late December 2026 | | | Imaging 12 weeks or later after treatment; surgery considered if disease remains | | |

### 7. Open Items

**Clinical review: head and neck oncology**

- T3 N2b M0; right-sided tumor and nodes
- Radiation with chemotherapy as the patient's choice over surgery
- 70 Gy in 35 fractions; cisplatin
- Smoking history; how the cancer was found
- 52 Gy as an estimate at #30 before the planning CT
- 27 days from extraction to the start of radiation; imaging after treatment

**Clinical review: dentistry**

- Findings and plan for #4, #30 and #17, including leaving #17
- `D7210` for both extractions, and both in one visit
- `D0150` for the oral evaluation
- A CDT code for the healing check. None is named
- Two weeks of healing; report wording and follow-up
- No fluoride therapy is mentioned

**Verify**

- Each guideline in [Basis](#basis) against its full text
- Whether the planning codes need approval before the planning CT on July 21. The request goes in on July 29
- Whether the request must include treatment delivery, and its 2026 code
- CPT cross-codes; claim type, KX modifier and diagnosis coding for the dental claim
- PCP and biopsy specialist: invented names; the specialist is placed at Fox Chase
- To be seen by July 27 on the referral: two weeks before the planned start

---

*Test and validation dataset for the Oral Health Data Exchange (ODE) Implementation Guide, under development through HL7 and sponsored by the PIE Work Group (PSS-2714). For connectathon and interoperability testing only.*
