# UC08A: Oral Evaluation Before Kidney Transplant — Humana Medicare Advantage

CMS Connectathon dental interoperability test dataset.

- Real organization names. Synthetic patient. Fictional practitioners. Every NPI is a test number from `npi/registry.json`, not the organization's own.
- Contains CDT codes, used with ADA permission solely for OHIA Connectathon testing. Descriptions are shorthand, not ADA nomenclature.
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

See also: [interactions](interactions/README.md), [companion guide](../../companion-guides/UC08-companion-guide.md), [readiness checklist](../../companion-guides/UC08-readiness-checklist.md), [UC08B](UC08B-Kidney-Transplant-Oral-Evaluation-original-medicare.md) (Original Medicare and Ohio Medicaid).

---

## Section I: Business Overview

Angela Brooks is a 58-year-old woman (DOB: 09/12/1968) with end-stage renal disease (`ICD-10: N18.6`) from type 2 diabetes. She has been on in-center hemodialysis every Monday, Wednesday, and Friday for 14 months. She has a Humana Medicare Advantage plan with a supplemental dental benefit.

Her nephrologist, Dr. Helen Voss of The Kidney and Hypertension Center, plans to refer her for a kidney transplant. Dr. Voss's office checks Angela's coverage. Humana requires a prior authorization for the transplant, and a dentist's oral evaluation report is part of the documentation. ⚠️

Angela has not had dental care in more than three years. Dr. Voss refers her to Cincinnati Health Department dental at Northside Health Center and asks that she be seen by February 16. ⚠️ The referral arrives with her diagnoses, medications and allergies. In addition, Angela has those records and her medications in her app.

Dr. Samuel Okafor, a general dentist, examines her two days later (`D0150`) and takes radiographs (`D0210`, `D0330`). He finds stage II, grade B periodontitis, an abscess on tooth #19 that is non-restorable, and retained roots at tooth #3.

Angela shares her medications from her app. Dr. Okafor's system also retrieves her medication history from Humana, her health plan. Both show Plavix, as does the referral. The referral and Angela's list show her daily low-dose aspirin, which she buys over the counter. Humana's history does not. ⚠️

Before treating, he asks Dr. Voss's office for her dialysis schedule and recent labs. The office answers the next day and advises a five-day Plavix holiday before the extractions. She receives heparin only during dialysis. All treatment is scheduled on non-dialysis days.

Over the next six weeks, Dr. Okafor extracts tooth #19 (`D7140`), removes the roots at #3 (`D7140`), and completes scaling and root planing in all four quadrants (`D4341` × 4: upper right 10, upper left 20, lower left 30, lower right 40). Four weeks later he finds no active infection and sends the oral evaluation report to Dr. Voss as structured data (`D0170`).

Dr. Voss's office submits the prior authorization to Humana with the oral evaluation report attached. Humana approves it. Dr. Voss then refers Angela to UC Health for transplant evaluation, where the transplant team confirms the authorization is approved.

Northside bills the exam and infection treatment to Humana's medical benefit. Angela continues periodontal maintenance (`D4910`) every three months, which Northside bills to her dental plan.

### Basis

- KDIGO's 2020 transplant candidate guideline (Rec. 10.4.1) suggests a dental evaluation before kidney transplant. Grade 2C.
- In an OK-CARE survey of 205 kidney care professionals, 80% do not routinely refer patients for dental evaluation and 68.8% report minimal communication with dental professionals. ⚠️
- CMS pays for a dental exam and infection treatment before transplant, and for dialysis patients, only when coordination between the medical and dental providers is documented.
- The five-day clopidogrel hold is expert opinion, December 2026.

---

## Section II: Narrative-to-Standards Mapping

Steps I1 through I7 are interactions in scope for testing. Steps 8 through 10 are out of scope.

| Step | What Happens | Standard | Key Transaction |
|---|---|---|---|
| I1 | Dr. Voss's office checks coverage requirements for the transplant | Da Vinci CRD / DTR | CDS Hook (`order-sign`); `Questionnaire` |
| I2 | Dr. Voss refers Angela for an oral evaluation | ODE / US Core | Transaction `Bundle`: `ODEMedicalToDentalReferral`, `ODEReferralTask`, clinical context |
| I2 | Northside accepts and schedules | ODE | `Task` → `accepted` |
| I2 | Dr. Voss's office and Angela's app are notified | Subscriptions Backport | Subscription on `Task` status |
| I3 | Angela's app retrieves her records; she shares her medications | US Core / SMART App Launch | Certified EHR API, §170.315(g)(10), with Angela's authorization |
| I4 | Northside retrieves Angela's medication history from Humana | Da Vinci PDex; CMS-0057-F | Provider Access API |
| | Dr. Okafor examines and diagnoses | ODE / US Core | `Encounter`, `Condition`, `Observation`, `Procedure` |
| I5 | Dr. Okafor asks Dr. Voss's office for labs and guidance; the office answers | Da Vinci CDex | Task-based data request; lab `Observation` resources |
| I6 | Dr. Okafor treats | ODE / US Core | `Procedure`; `Task` → `in-progress` |
| I6 | Dr. Okafor sends the oral evaluation report | ODE | `DiagnosticReport` on `Task.output`; `Task` → `completed` |
| I6 | Dr. Voss's office closes the referral | ODE | `ServiceRequest` → `completed` |
| I7 | Dr. Voss's office submits the prior authorization with the oral evaluation report | Da Vinci PAS / CDex | `Claim` (PA); `$submit-attachment`; `ClaimResponse` |
| 8 | Northside bills the medical plan | X12 | 837D. Out of scope |
| 9 | Northside bills the dental plan | X12 | 837D. Out of scope |
| 10 | Dr. Voss refers Angela to the transplant center | Outside ODE | Out of scope |

---

## Section III: Technical Overview

### Implementation Guides

| Implementation Guide | Role |
|---|---|
| US Core | Patient, conditions, medications, allergies, labs, coverage |
| ODE (under development; HL7 PIE Work Group, PSS-2714) | Referral, Task, dental procedures, oral evaluation report |
| Da Vinci CDex | Information request; attachments |
| Da Vinci PDex | Provider Access API |
| SMART App Launch | Authorization |
| Subscriptions Backport | Status notifications |
| Da Vinci CRD / DTR / PAS | Coverage requirements and prior authorization for the transplant |

### Key FHIR Resources

| Resource | Profile | Purpose |
|---|---|---|
| `ServiceRequest` | `ODEMedicalToDentalReferral` | The referral |
| `Task` | `ODEReferralTask` | Tracks the referral through the oral evaluation report |
| `Condition`, `AllergyIntolerance` | US Core | Sent with the referral |
| `MedicationRequest`, `MedicationDispense` | US Core / PDex | Medications from Angela's app and from the payer |
| `Observation` (lab) | US Core | Returned labs |
| `Observation` (dental) | `ODEObservation` | Periodontal findings, dentition, re-evaluation findings |
| `DocumentReference` | `ODEReferralDocumentReference` | Referral note, medication guidance |
| `List` | `ODEMedicationList` | Medication list from Angela's app |
| `Procedure` | US Core | Dental treatment, radiographs |
| `DiagnosticReport` | `ODEOralEvaluationReport` | The oral evaluation report |
| `Coverage` | US Core | Medical benefit and supplemental dental benefit |
| `Claim` (PA), `ClaimResponse`, `Questionnaire` | Da Vinci PAS / DTR | Prior authorization |

### Test Objectives

| Interaction | What is tested |
|---|---|
| I1 | Humana returns the prior authorization requirement and the documentation it needs. |
| I2 | Northside receives a referral from an unaffiliated nephrology practice. |
| I3 | Northside receives a medication list from Angela's app and stores it separately from the payer's medication history. |
| I4 | Northside retrieves Angela's medication history from Humana. |
| I5 | Northside requests labs and guidance from Dr. Voss's office and receives them as data. |
| I6 | Dr. Voss's office receives the oral evaluation report as structured data and closes the referral. |
| I7 | Dr. Voss's office submits the prior authorization with the oral evaluation report attached, and Humana approves it. |

Each interaction has its own write-up in [`interactions/`](interactions/README.md).

### Profile Gap Found

- `ODEMedicalToDentalReferral` expects a CPT or HCPCS code. No such code describes an oral evaluation before transplant.

---

## Section IV: EDI Transactions

FHIR is additive to EDI. Claims move by X12 and are out of scope for this test.

| X12 Transaction | Use | Note |
|---|---|---|
| 270 / 271 | Eligibility | Humana Dental via Availity |
| 837D | Claim to the medical benefit (step 8) | Payer ID 73288; KX; ICD-10 |
| 837D | Claim to the dental benefit (step 9) | Payer ID 73288 |
| 835 | Remittance | One per claim |

### CDT Codes (CDT 2027)

| CDT | Description | Use | Site | Billed to |
|---|---|---|---|---|
| `D0150` | Comprehensive oral evaluation | Oral evaluation | None | Medical plan |
| `D0210` | Full-mouth radiographic series | Oral evaluation | None | Medical plan |
| `D0330` | Panoramic radiograph | Oral evaluation | None | Medical plan |
| `D7140` | Extraction, erupted tooth or exposed root | Teeth #19 and #3 | Tooth | Medical plan |
| `D4341` | Scaling and root planing, 4+ teeth per quadrant | Four quadrants | Quadrant (10, 20, 30, 40) | Medical plan |
| `D0170` | Re-evaluation, limited, problem-focused | Re-evaluation visit | None | Medical plan |
| `D4910` | Periodontal maintenance | After the report | None | Dental plan |

Lines billed to the medical plan carry the KX modifier and ICD-10 diagnosis codes. ⚠️

### LOINC Codes ⚠️

| LOINC | Description |
|---|---|
| `718-7` | Hemoglobin |
| `777-3` | Platelets |
| `6301-6` | INR |
| `2823-3` | Potassium |
| `4548-4` | Hemoglobin A1c |
| `57133-1` | Referral note |

---

## Appendix: Data

### 0. Encounters

| # | Date | Day | Encounter | Location |
|---|---|---|---|---|
| 1 | 2027-02-02 | Tue | Nephrology visit; dental referral placed | The Kidney and Hypertension Center |
| 2 | 2027-02-04 | Thu | Dental evaluation and radiographs | Northside |
| 3 | 2027-02-11 | Thu | Extraction #19; root removal #3 | Northside |
| 4 | 2027-02-16 | Tue | Scaling and root planing, right side | Northside |
| 5 | 2027-02-18 | Thu | Scaling and root planing, left side | Northside |
| 6 | 2027-03-16 | Tue | Re-evaluation; report | Northside |
| 7 | 2027-06-15 | Tue | Periodontal maintenance | Northside |

Seven encounters, all ambulatory, all on non-dialysis days. Dialysis sessions and the 2027-02-05 data return are not encounters.

### 1. Patient

| Element | Value |
|---|---|
| Name | Angela Brooks |
| Date of birth | 1968-09-12 |
| Sex | Female |
| Chart number (nephrology) | `KHC-0061142` |
| Chart number (Northside) | `NS-0048821` |
| Phone | (513) 555-0142 |
| Address | 2714 Hackberry Street, Cincinnati, OH 45206 |
| Race / Ethnicity | Asked, declined to answer |

**Conditions**

| Condition | ICD-10-CM |
|---|---|
| End-stage renal disease | `N18.6` |
| Dependence on renal dialysis | `Z99.2` |
| Type 2 diabetes with diabetic chronic kidney disease | `E11.22` |
| Hypertensive chronic kidney disease, stage 5 or ESRD | `I12.0` |
| Long-term insulin use | `Z79.4` |

Dialysis access: left forearm arteriovenous fistula. No blood pressure cuff or IV on the left arm. No known drug allergies.

**Medications** (RxNorm ⚠️; doses omitted)

| Medication | Purpose | Relevance to dental care |
|---|---|---|
| Insulin glargine | Diabetes | Confirm meal and insulin taken before morning visits |
| Amlodipine | Hypertension | Calcium channel blockers are associated with gingival enlargement |
| Carvedilol | Hypertension | |
| Aspirin, low dose, daily | Cardiovascular prevention | Antiplatelet. Over the counter. Continued through dental surgery |
| Clopidogrel (Plavix) | ⚠️ See Appendix 7 | Held five days before the extractions (2027-02-06 to 2027-02-10) |
| Atorvastatin | Lipids | |
| Sevelamer carbonate | Phosphate binder | |
| Cinacalcet | Secondary hyperparathyroidism | |
| Heparin, unfractionated | Given during dialysis sessions only | Reason invasive care is scheduled on non-dialysis days |
| Epoetin alfa | Anemia; given at dialysis | |

No oral anticoagulant. No bisphosphonate or denosumab.

**Medication sources reaching Northside** ⚠️

| Source | Path | Compared with the list above |
|---|---|---|
| Dr. Voss | Referral note (I2) | Complete, without doses |
| Angela's app | §170.315(g)(10) patient access from Dr. Voss's practice | No heparin or epoetin alfa |
| Humana | Provider Access API | No aspirin; no heparin or epoetin alfa. Fill date 2027-01-12 assumed |

### 2. Coverage

| Element | Medical health plan | Dental plan |
|---|---|---|
| Payer | Humana | Humana Dental |
| Plan | Humana Medicare Advantage ⚠️ | Supplemental dental benefit ⚠️ |
| Member ID | `H12345678` | Same |
| Relationship | Self | Self |
| Period | 2027-01-01 to 2027-12-31 | Same |
| Billed for | Exam and infection treatment | Periodontal maintenance |

### 3. Organizations

| Element | The Kidney and Hypertension Center (referring) | Northside Health Center (rendering) | UC Health (transplant center) |
|---|---|---|---|
| Legal name | ⚠️ | City of Cincinnati (Cincinnati Health Department) | University of Cincinnati Medical Center, LLC |
| NPI (test) | 2900000219 | 2900000227 | 2900000235 |
| Address | 4805 Montgomery Road #156, Cincinnati, OH 45212 | 3917 Spring Grove Avenue, Cincinnati, OH 45223 | 234 Goodman Street, Cincinnati, OH 45219 |
| System | EHR ⚠️ | Practice management system ⚠️, interim FHIR server | EHR ⚠️ |
| Role | Sends the dental referral; receives the oral evaluation report; requests the prior authorization | Examines, treats, reports | Receives the transplant referral (step 10) |

| Element | Humana (payer) |
|---|---|
| Dental payer ID | 73288 |
| Portal | Availity, Humana Dental |
| FHIR endpoint (hypothetical) | `https://fhir.humana.example.org/r4` |

### 4. Practitioners (fictional)

| Name | Role | Organization | Test NPI | Taxonomy |
|---|---|---|---|---|
| Helen Voss, MD | Nephrologist; referring | The Kidney and Hypertension Center | 2100000241 | `207RN0300X` |
| Samuel Okafor, DDS | General dentist; rendering | Northside | 2100000258 | `1223G0001X` |

### 5. Workflow Data

**Coverage requirements (I1)**

| Element | Value |
|---|---|
| Date | 2027-02-02 |
| From / to | Dr. Voss's office / Humana |
| Result | Prior authorization required for the transplant; oral evaluation report listed as documentation ⚠️ |

**Referral (I2)**

| Element | Value |
|---|---|
| Identifier | `urn:ohia:referral-id` \| `REF-2027-008` |
| Status / intent | active / order |
| To be seen by | 2027-02-16 ⚠️ |
| Code | Text: "Pre-transplant oral evaluation and treatment" |
| Reason codes | `Z01.818`, `N18.6`, `Z99.2` |
| Requester | Dr. Voss |
| Performer | Northside Health Center |
| Authored | 2027-02-02 |

**Information request (I5)**

| Element | Value |
|---|---|
| Mechanism | Da Vinci CDex data request |
| From / to | Dr. Okafor / Dr. Voss's office |
| Requested | 2027-02-04 |
| Content | Dialysis schedule, recent labs, guidance on blood thinners |
| Answered | 2027-02-05 |

**Labs returned**

| Test | LOINC | Value | Collected |
|---|---|---|---|
| Hemoglobin | `718-7` | 10.8 g/dL | 2027-02-03 |
| Platelets | `777-3` | 182 ×10³/µL | 2027-02-03 |
| INR | `6301-6` | 1.0 | 2027-02-03 |
| Potassium | `2823-3` | 4.9 mmol/L | 2027-02-03 |
| Hemoglobin A1c | `4548-4` | 7.4 % | 2027-01-13 |

Platelet count and INR are within normal limits.

**Guidance returned** ⚠️

- Dialysis Monday, Wednesday, Friday mornings. Schedule invasive care on other days, preferably the day after a session.
- Heparin during dialysis only. Continue aspirin.
- Hold clopidogrel five days before the extractions (expert opinion).
- Left arm: no blood pressure cuff, no venous access.
- Avoid NSAIDs. Select and dose any antibiotic or analgesic for ESRD; on dialysis days, give after the session.
- Antibiotic prophylaxis: per the nephrologist.

**Dental findings (2027-02-04)**

| Finding | Detail |
|---|---|
| Periodontitis | Generalized, Stage II, Grade B. Probing depths 4–5 mm, generalized bleeding on probing, radiographic horizontal bone loss, heavy calculus |
| Tooth #19 | Periapical abscess: periapical radiolucency with localized swelling; gross caries; non-restorable |
| Tooth #3 | Retained roots; periapical radiolucency |
| Dentition | 28 teeth present, counting #3 as retained roots; third molars (#1, #16, #17, #32) previously removed |
| Other | Dry mouth reported |

Universal tooth numbering.

**Procedures**

| Date | CDT | Procedure | Site |
|---|---|---|---|
| 2027-02-11 | `D7140` | Extraction | Tooth 19 |
| 2027-02-11 | `D7140` | Extraction of retained roots | Tooth 3 |
| 2027-02-16 | `D4341` | Scaling and root planing | Upper right quadrant (10): teeth 2, 4–8 |
| 2027-02-16 | `D4341` | Scaling and root planing | Lower right quadrant (40): teeth 25–31 |
| 2027-02-18 | `D4341` | Scaling and root planing | Upper left quadrant (20): teeth 9–15 |
| 2027-02-18 | `D4341` | Scaling and root planing | Lower left quadrant (30): teeth 18, 20–24 |
| 2027-06-15 | `D4910` | Periodontal maintenance | Full mouth |

No intraoperative or post-operative complications recorded. Extraction sites were healing normally at the 2027-02-16 check.

**Re-evaluation (2027-03-16)**, about four weeks after scaling and root planing, to allow tissue response before assessing

- Extraction sites are healed
- No swelling, drainage, or symptomatic tooth
- Bleeding on probing is markedly reduced
- No active oral infection identified on clinical and radiographic examination

**Oral evaluation report (I6, `DiagnosticReport`)**

| Element | Value |
|---|---|
| Date | 2027-03-16 |
| Author | Dr. Okafor |
| Code | Text: "Oral evaluation report before kidney transplant" |
| Summary | Treatment complete. Tooth #19 extracted, roots at #3 removed, scaling and root planing completed. Extraction sites healed. No active oral infection. |
| Outcome | Findings, treatment complete |
| Recommendation | Periodontal maintenance every three months |
| Delivery | To Dr. Voss, on `Task.output` of `REF-2027-008`; `Task` → `completed` |

**Prior authorization (I7)**

| Element | Value |
|---|---|
| Submitted | 2027-03-17, by Dr. Voss's office |
| Attachment | The oral evaluation report from I6 |
| Decision | Approved, 2027-03-19 |

### 6. Timeline

| Date | Day | Time | Event | Step | Transaction |
|---|---|---|---|---|---|
| 2027-02-02 | Tue | 09:00 | Nephrology visit | | |
| 2027-02-02 | Tue | 09:20 | Coverage requirements checked | I1 | CRD / DTR |
| 2027-02-02 | Tue | 11:00 | Dental referral sent | I2 | Transaction `Bundle` |
| 2027-02-02 | Tue | 11:30 | Northside accepts and schedules | I2 | `Task` → `accepted` |
| 2027-02-04 | Thu | 09:45 | Angela shares her medications | I3 | Patient app |
| 2027-02-04 | Thu | 09:50 | Northside retrieves medication history from Humana | I4 | Provider Access API |
| 2027-02-04 | Thu | 10:00 | Dental evaluation and radiographs | | |
| 2027-02-04 | Thu | 11:15 | Information request | I5 | CDex data request |
| 2027-02-05 | Fri | 14:00 | Labs and guidance returned | I5 | CDex |
| 2027-02-06 | Sat | | Clopidogrel held | | |
| 2027-02-11 | Thu | 10:00 | Extraction #19; root removal #3 | I6 | `Task` → `in-progress` |
| 2027-02-16 | Tue | 10:00 | Scaling and root planing, right side | I6 | |
| 2027-02-18 | Thu | 10:00 | Scaling and root planing, left side | I6 | |
| 2027-03-16 | Tue | 10:00 | Re-evaluation | I6 | |
| 2027-03-16 | Tue | 11:30 | Oral evaluation report sent to Dr. Voss | I6 | `DiagnosticReport`; `Task` → `completed` |
| 2027-03-16 | Tue | 11:35 | Dr. Voss's office closes the referral | I6 | `ServiceRequest` → `completed` |
| 2027-03-16 | Tue | 15:00 | Claim to the medical plan | 8 | 837D |
| 2027-03-17 | Wed | 09:00 | Prior authorization submitted with the oral evaluation report | I7 | PAS `Claim` |
| 2027-03-19 | Fri | 13:00 | Prior authorization approved | I7 | `ClaimResponse` |
| 2027-03-22 | Mon | | Dr. Voss refers Angela to the transplant center | 10 | |
| 2027-06-15 | Tue | 10:00 | Periodontal maintenance | | |
| 2027-06-15 | Tue | 15:00 | Claim to the dental plan | 9 | 837D |

### 7. Open Items

**Clinical review**

- The date Angela should be seen by, and what it depends on
- Treatment sequence and visit spacing
- `D7140` for both teeth; `D0170` for the re-evaluation visit
- The roots at #3 are taken to be exposed to the mouth, not below the gingiva. The December 15 version said "retained roots below the gingiva" and used a surgical code. An older Finnish clinical study, cited in a [2022 review of retained roots](https://pmc.ncbi.nlm.nih.gov/articles/PMC9324791/), found a radiolucency at 81% of exposed roots ⚠️. Removal without cutting suits a patient on aspirin and dialysis. If the dentist has to cut soft tissue or bone, `D7140` is the wrong code
- `D0210` and `D0330` on the same date
- Stage II, Grade B staging with an HbA1c of 7.4%
- Clopidogrel indication, and who advises the hold
- Antibiotic prophylaxis and medication guidance
- Lab values
- Descriptions restored from the December 15 version: findings at #19 and #3, heavy calculus, dry mouth, the healing check, the re-evaluation, why each medicine matters, care the day after dialysis, medicines after the session, the left arm, the teeth in each quadrant, in-center dialysis, unfractionated heparin, and normal platelet count and INR
- The re-evaluation is "clinical and radiographic", but no radiograph is listed on 2027-03-16
- Report wording

**Verify**

- The nephrology practice's legal name
- That the nephrology practice uses a certified EHR, so Angela's app can retrieve her records
- Dr. Voss's name against the practice's provider list
- Northside practice management system; whether Northside performs these extractions
- LOINC and RxNorm codes; quadrant code system
- CDT 2027 descriptors
- OK-CARE statistics before external use
- Content of the patient-supplied list and of the payer's medication history
- KX and diagnosis coding rules for the medical-plan claim
- Humana's prior authorization requirement, and the oral evaluation report as documentation
- Whether the nephrologist or the transplant center requests the prior authorization
- Humana plan, contract ID, and dental plan code
- `D4910` coverage under the dental benefit
- Northside's network status with Humana Dental

---

*Test and validation dataset for the Oral Health Data Exchange (ODE) Implementation Guide, under development through HL7 and sponsored by the PIE Work Group (PSS-2714). For connectathon and interoperability testing only.*
