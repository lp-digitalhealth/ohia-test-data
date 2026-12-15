# CMS Connectathon — Dental Interoperability Test Dataset
## Use Case UC06B: Pre-Kidney-Transplant Dental Clearance — Dual-Eligible (Original Medicare and Ohio Medicaid)

**Status:** Draft for OHIA review. Clinical content requires sign-off by a practicing clinician before use (see Appendix 8).
**Distribution:** Contains CDT codes. Private repository only; for OHIA members licensed to use CDT for testing. Descriptions are plain-language shorthand, not ADA nomenclature; take official descriptors from the licensed CDT 2027 manual.
**Data provenance:** Real organizations and real organization NPIs. **Synthetic patient.** **Fictional practitioners with placeholder NPIs** that are not assigned to anyone. No real person's data appears in this document.
**Verification marks:** ⚠️ = unverified; confirm before use.

---

## Table of Contents

- [Section I: Business Overview](#section-i-business-overview)
- [Section II: Narrative-to-Standards Mapping](#section-ii-narrative-to-standards-mapping)
- [Section III: Technical Overview](#section-iii-technical-overview)
- [Section IV: EDI Transactions](#section-iv-edi-transactions)
- [Appendix: Data](#appendix-data)

---

## Section I: Business Overview

Angela Brooks is a 58-year-old woman (DOB: 09/12/1968) with **end-stage renal disease** (`ICD-10: N18.6`) caused by type 2 diabetic kidney disease. She has received in-center hemodialysis on a **Monday / Wednesday / Friday** schedule for 14 months through a left forearm arteriovenous fistula. She is **dual-eligible**: Original Medicare through her ESRD entitlement, and Ohio Medicaid managed care through CareSource.

Her nephrologist refers her for kidney transplant evaluation at **UC Health (University of Cincinnati Medical Center)**. On a non-dialysis day she is seen by **Dr. Elena Marsh**, a transplant nephrologist, and **Dana Whitcomb, RN**, her pre-transplant coordinator. The program's evaluation protocol lists a **dental evaluation and clearance** among the items that must be complete before the selection committee reviews a candidate. Angela has not had dental care in more than three years. The committee is scheduled to review her on **2027-03-25**, which sets the deadline.

**The trigger for the dental clearance is the transplant program's own protocol, not a payer rule.** This is the principal difference from UC01, where the payer surfaced the requirement.

Dr. Marsh refers Angela to **Cincinnati Health Department dental services at Northside Health Center**, a federally qualified health center unaffiliated with UC Health. The referral, her diagnoses, medication list, and allergies arrive in the dental practice management system as structured data. Ms. Whitcomb follows the referral's status from the transplant program's side.

**Dr. Samuel Okafor**, a general dentist, examines Angela two days later with a comprehensive evaluation and a full-mouth radiographic series. He finds:

- **Generalized periodontitis, Stage III, Grade C**
- **Tooth #19:** periapical abscess; non-restorable
- **Tooth #3:** retained roots below the gingiva with a periapical radiolucency

Before operating, Dr. Okafor asks the transplant team for her dialysis schedule, anticoagulant and antiplatelet exposure, recent laboratory values, and any guidance on medication selection. The next day the team returns the structured data: heparin is given only during dialysis, she takes low-dose aspirin daily and no oral anticoagulant, and her platelet count and INR are within normal limits. All invasive care is scheduled on **non-dialysis days**.

Over three treatment visits Dr. Okafor removes tooth #19 and the residual roots of #3, then completes scaling and root planing in all four quadrants. Four weeks later he re-evaluates her, finds the surgical sites healed and no active oral infection, and returns a **structured dental clearance** to UC Health, nine days ahead of the committee date.

On 2027-03-25 the selection committee approves Angela for listing, and she is placed on the kidney transplant waitlist the next day. Original Medicare requires no prior authorization, so no payer step sits between the committee's decision and listing. While waitlisted, she continues periodontal maintenance at Northside every three months so the clearance stays current.

Northside still needs to be paid, and the care falls to two unaffiliated payers. The clearance exam and the treatment that eliminated infection fall under **Medicare**, as dental services inextricably linked to a covered medical service. The maintenance visits are routine dental care, which Medicare excludes, and fall under her **Ohio Medicaid dental benefit**. **This use case does not model claim submission.** It defines two standardized, non-financial, claims-ready packages, assembled from the clinical trail already established by the referral, the interim data, and the clearance, that a practice management system or clearinghouse can convert into the format each payer requires.

### Why this use case

| Evidence | What it supports | Limits |
|---|---|---|
| KDIGO 2020 guideline on kidney transplant candidates, Rec. 10.4.1 | Dental evaluation is suggested before kidney transplantation | Graded 2C: a weak recommendation on low-quality evidence |
| OK-CARE survey of 205 kidney care professionals (reported at ASN Kidney Week 2026) | 80% do not routinely refer CKD or ESKD patients for dental evaluation; 68.8% report minimal communication with dental professionals; 68.3% would join a pilot | Self-reported; international sample |
| CMS Medicare dental coverage policy | Medicare pays for a dental exam and infection elimination before organ transplant and for ESRD dialysis patients, **only when coordination between the medical and dental providers is documented** | Scope is infection elimination, not routine care |
| National study of 720,348 patients referred for kidney transplant (2014–2025) | 48% reached evaluation; 19% reached the waitlist | Context only. The study does not identify dental clearance as a cause of attrition |

**What this use case does not claim:** that dental clearance improves graft or patient outcomes. That evidence is limited and contested, and a 2019 editorial in the oral medicine literature questions the practice. The need demonstrated here is **access, coordination, and coverage documentation**: the referral loop is itself the evidence that payment depends on.

> ⚠️ The statistics above are sourced but are **not yet in the OHIA defensible-statistics set**. Confirm before external use.

---

## Section II: Narrative-to-Standards Mapping

Steps marked **ODE (Under Development)** are governed by the Oral Health Data Exchange IG, under development through HL7 (PIE Work Group, PSS-2714).

| What Happens (Business Language) | Implementation Guide / Standard | Key Transaction |
|---|---|---|
| **Evaluation begins:** the transplant program's protocol lists dental clearance as a required item. | US Core | `CarePlan` (evaluation plan) and `ServiceRequest` at UC Health. |
| **Refer to the dental provider:** Dr. Marsh sends the referral with diagnoses, medication list, and allergies. | ODE (Under Development) / US Core | Transaction `Bundle`: `ODEMedicalToDentalReferral` + `ODEReferralTask` (`requested`) + US Core clinical context + `ODEMedicationList`. |
| **Track the referral:** the coordinator follows status without phone calls. | FHIR Subscriptions Backport | Subscription on `ode-referral-status`; fires on `Task.status` / `businessStatus` change. |
| **Accept and schedule:** Northside accepts and books a non-dialysis day. | ODE (Under Development) | `Task` → `accepted`; `businessStatus` = `scheduled`. |
| **Examine and diagnose:** comprehensive evaluation, radiographs, periodontal charting. | ODE (Under Development) / US Core | `Encounter`, `Condition`, `ODEPeriodontalObservation`, `DocumentReference` (radiographs). |
| **Request clinical information:** Dr. Okafor asks for dialysis schedule, anticoagulation status, and labs. | ODE (Under Development) | `Task.note` (the Clinical Order Workflows "letter" mechanism). **Not** a `ServiceRequest`, `Communication`, or `CommunicationRequest`. |
| **Return the information:** the transplant team sends labs and medication detail. | ODE (Under Development) / US Core | `POST /Task/{id}/$append-interim` with US Core laboratory `Observation` resources; attaches to `Task.output`; `businessStatus` = `interim-results`. |
| **Treat:** extraction, root removal, scaling and root planing. | ODE (Under Development) / US Core | `ODEDentalProcedure` (CDT + tooth where applicable); `Task` → `in-progress`. |
| **Clear:** Dr. Okafor returns the structured clearance. | ODE (Under Development) / CDex | `ClinicalImpression` attached to `Task.output` on the **same Task**; `Task` → `completed`. |
| **Committee approves; list:** Angela is placed on the waitlist. | US Core | `CarePlan` update at UC Health. No prior authorization; CRD, DTR, and PAS are not exercised. |
| **Assemble claims-ready packages:** medical-benefit and dental-benefit. | ODE (Under Development) / CARIN Blue Button | Two `ODEDentalClaim` resources via `POST /ExplanationOfBenefit`. Non-financial; not submissions. |
| **Maintain:** periodontal maintenance while waitlisted. | ODE (Under Development) | `ODEDentalProcedure`; feeds the dental-benefit package. |

---

## Section III: Technical Overview

This use case exercises a cross-organizational workflow between a transplant center's EHR and an unaffiliated safety-net dental practice, with two unaffiliated payers behind it. It tests a protocol-triggered medical-to-dental referral, a mid-referral information exchange, a structured clearance, and two claims-ready packages for one clinical episode.

### Implementation Guides

| Implementation Guide | Purpose in This Use Case |
|---|---|
| **US Core** | Patient, conditions, medications, allergies, encounters, laboratory observations, and coverage exchanged across both organizations |
| **Oral Health Data Exchange IG (ODE)** | Under development. Referral (`ODEMedicalToDentalReferral`), workflow (`ODEReferralTask`), interim content (`$append-interim`), dental procedures and periodontal observations, and claims sharing (`ODEDentalClaim`) |
| **HL7 Clinical Order Workflows (COW)** | The Task + ServiceRequest pattern ODE extends; one coordination Task per request |
| **Da Vinci CDex** | Provider-to-provider return of the structured clearance; `$submit-attachment` if UC Health requests the radiographs |
| **CARIN Blue Button** | Parent of `ODEDentalClaim` (Professional/NonClinician Basis) |
| **SMART App Launch / Backend Services** | Authorization between the two organizations' systems |
| **FHIR Subscriptions Backport** | Status notifications to the transplant coordinator and to the patient's app |


### Key FHIR Resources Exercised

| FHIR Resource | Source IG / Profile | Purpose in This Use Case |
|---|---|---|
| `Patient` | US Core | Identity matching between UC Health and Northside without a shared patient index |
| `Coverage` | US Core | Two coverages: Original Medicare and CareSource Ohio Medicaid |
| `Practitioner` / `PractitionerRole` / `Organization` | US Core | Referring (transplant nephrology) and rendering (general dentistry) parties |
| `ServiceRequest` | ODE `ODEMedicalToDentalReferral` | The dental evaluation and clearance referral |
| `Task` | ODE `ODEReferralTask` | **One Task** tracks the referral and the clearance; `output` carries interim data and the clearance |
| `Condition` | US Core | ESRD and related conditions; dental diagnoses |
| `MedicationRequest` + `List` | US Core / ODE `ODEMedicationList` | Medication list sent with the referral |
| `AllergyIntolerance` | US Core | Sent with the referral |
| `Observation` (laboratory) | US Core | Hemoglobin, platelets, INR, potassium, HbA1c returned via `$append-interim` |
| `Observation` (periodontal) | ODE `ODEPeriodontalObservation` | Probing depths and bleeding on probing |
| `DocumentReference` | ODE `ODEReferralDocumentReference` | Referral note; full-mouth radiographs |
| `Procedure` | ODE `ODEDentalProcedure` | Extraction, root removal, scaling and root planing, maintenance |
| `ClinicalImpression` | ODE (Under Development) | The structured dental clearance |
| `ExplanationOfBenefit` | ODE `ODEDentalClaim` | Two non-financial claims-ready packages (`use: claim`) |
| `Subscription` | Subscriptions Backport | Status events |
| `Provenance` | US Core | Who created and transmitted each resource |


### The Two Claims-Ready Packages

Both use `ODEDentalClaim`: `status: draft`, `outcome: queued`, no pricing or adjudication. Neither is a claim submission. Line detail is in Appendix 5.

| | Package 1 — Medical benefit | Package 2 — Dental benefit |
|---|---|---|
| Services | Clearance exam, radiographs, extraction, root removal, scaling and root planing, re-evaluation | Periodontal maintenance while waitlisted |
| Basis | Dental services inextricably linked to a covered medical service (transplant; ESRD dialysis) | Routine dental benefit |
| Coding | CDT + **KX modifier on every line** + ICD-10 | CDT, **no KX** |
| `careTeam` | `referring` (Dr. Marsh) and `rendering` (Dr. Okafor) | `rendering` only — see test objective 6 |
| Insurer | Medicare (Original Medicare, Part B) | CareSource (Ohio Medicaid dental) |

**Two payers, one package shape.** Package 1 is destined for the Medicare Administrative Contractor serving Ohio; Package 2 for CareSource's Medicaid dental benefit. Both coverages appear in `insurance[]` on Package 1, with Medicare focal. Package 2 carries CareSource as focal ⚠️ confirm whether CareSource also expects Medicare listed when the service is one Medicare excludes.

**Federally qualified health center caveat:** health centers bill Medicare and Medicaid under their own payment rules. How a health center bills Medicare for inextricably linked dental services is ⚠️ unconfirmed and may change the downstream transaction. The package shape is unaffected.

No CPT crosswalk is populated. A Medicare contractor billing article directs that the CDT code be used where it identifies the service more accurately than CPT, and no payer in this version requires a CPT equivalent. ⚠️ Confirm with the receiving payer.

### Cross-Cutting Test Objectives

1. **One episode, two unaffiliated payers, one package shape. The same profile produces a medical-payer package and a dental-payer package for one patient and one provider. Tests the dual-direction design UC01 anticipated.**
2. **Protocol-triggered referral.** The referral originates from the transplant program's evaluation protocol, with no payer rule in the loop. Tests `ODEMedicalToDentalReferral` end to end between unaffiliated organizations.
3. **One Task, whole episode.** Referral, information request, interim data, and clearance all ride one `ODEReferralTask`.
4. **Coded interim content.** Unlike UC01's dosimetry, the returned laboratory values have established LOINC codes. Tests `$append-interim` with fully coded US Core observations.
5. **Named finding — `item.bodySite` is required and tooth-bound.** Of the ten lines across both packages, only two (the extraction and the root removal) identify a tooth. Evaluations and radiographs have no site; scaling and root planing is reported by quadrant; maintenance is full-mouth. The profile as drafted cannot validate eight of ten lines. Quadrant procedures need an area-of-oral-cavity designation ⚠️ confirm the code system in HL7 THO.
6. **Named finding — `careTeam` requires both `referring` and `rendering`.** That holds for Package 1. Package 2 has no referring provider, so the constraint fails in the dental-benefit direction.
7. **Named finding — referral service coding.** `ODEMedicalToDentalReferral` makes CPT/HCPCS must-support and CDT not. No CPT code naturally describes "dental evaluation and clearance," and the payer guidance above prefers CDT. The referral in this dataset carries `code.text` only.
8. **Named finding — scaling and root planing under the medical benefit.** Whether a payer treats it as elimination of infection is unconfirmed. Lines 5–8 of Package 1 are the test.
9. **Named finding — secondary coverage.** Package 1 carries two `insurance[]` entries. This exercises the secondary-coverage gap recorded in the CMS-1500 crosswalk (Boxes 9 and 11d), which no earlier use case reached.
10. **Health center billing.** Whether the package needs any element specific to federally qualified health center billing.

---

## Section IV: EDI Transactions

**FHIR is additive to EDI here.** The claims-ready packages are the upstream, interoperable source from which a conformant X12 transaction is generated; X12 remains the submission and remittance standard. Because the services are coded in CDT, **837D** is the downstream claim transaction for both packages.

### EDI Transactions in Scope

| X12 Transaction | Trigger | Scope Note |
|---|---|---|
| **270 / 271** — Eligibility | Northside verifies both coverages before Encounter 2 | Medicare and CareSource |
| **837D** — Dental claim to Medicare | Generated from Package 1 | KX on every line; ICD-10 required; destination is the Ohio Medicare Administrative Contractor ⚠️ confirm contractor and health center billing mechanics |
| **837D** — Dental claim to Medicaid | Generated from Package 2 | CareSource dental ⚠️ payer ID and routing unconfirmed; Ohio plans route provider claims through the state's fiscal intermediary |
| **835** — Remittance | Each payer adjudicates | One from each payer |
| **Coordination of benefits** | Medicare cost-sharing on Package 1 | ⚠️ Crossover handling for a dual-eligible patient unconfirmed |

### CDT Code Set

CDT 2027 applies to all dates of service. CDT 2027 deletes no codes; ⚠️ confirm that none of its 33 revisions changes a descriptor below.

| CDT | Plain description | Used for | Site reporting |
|---|---|---|---|
| `D0150` | Comprehensive oral evaluation | Clearance exam | None |
| `D0210` | Full-mouth intraoral radiographic series | Clearance exam | None |
| `D7210` | Surgical extraction of an erupted tooth (bone removal and/or sectioning) | Tooth #19 | Tooth |
| `D7250` | Removal of residual tooth roots (cutting procedure) | Tooth #3 | Tooth |
| `D4341` | Scaling and root planing, four or more teeth per quadrant | All four quadrants | Quadrant |
| `D0170` | Re-evaluation, limited, problem-focused (not post-operative) | Periodontal re-evaluation and clearance | None |
| `D4910` | Periodontal maintenance | Waitlist phase | None (full mouth) |

**Coding notes**

- UC01 reports `D7210` for all three of its extractions, including a routine extraction and an impacted third molar. That is not carried forward. Here `D7210` is used once, for a tooth that requires sectioning.
- `D4355` (debridement to enable evaluation) is deliberately not used; the comprehensive evaluation was completed at the first visit.
- `D9311` (consultation with a medical health care professional) describes the information exchange in Interaction 2. It is documented but not placed on either package ⚠️ payer acceptance unknown.
- No implant, restorative, or prosthetic service appears. Those fall outside infection elimination.

### LOINC Codes in Scope

⚠️ Codes are from memory of standard laboratory LOINCs; confirm each in LOINC before building resources.

| LOINC | Description | FHIR Resource | Use in This Case |
|---|---|---|---|
| `718-7` | Hemoglobin, blood | `Observation` | Returned via `$append-interim` |
| `777-3` | Platelets, blood, automated count | `Observation` | Returned via `$append-interim` |
| `6301-6` | INR, platelet-poor plasma | `Observation` | Returned via `$append-interim` |
| `2823-3` | Potassium, serum or plasma | `Observation` | Returned via `$append-interim` |
| `4548-4` | Hemoglobin A1c, blood | `Observation` | Returned via `$append-interim` |
| `57133-1` | Referral note | `DocumentReference` | Sent with the referral |
| *(text only)* | Full-mouth radiographic series | `DocumentReference` | ⚠️ No LOINC confirmed; use `type.text` |

---

## Appendix: Data

### 0. Encounter Enumeration

| # | Date | Day | Encounter | Location | Class |
|---|---|---|---|---|---|
| 1 | 2027-02-02 | Tue | Transplant evaluation; dental referral placed | UC Health | Ambulatory |
| 2 | 2027-02-04 | Thu | Comprehensive dental evaluation and radiographs | Northside Health Center | Ambulatory |
| 3 | 2027-02-09 | Tue | Surgical extraction #19; removal of residual roots #3 | Northside Health Center | Ambulatory |
| 4 | 2027-02-16 | Tue | Scaling and root planing, upper right and lower right; post-operative check | Northside Health Center | Ambulatory |
| 5 | 2027-02-18 | Thu | Scaling and root planing, upper left and lower left | Northside Health Center | Ambulatory |
| 6 | 2027-03-16 | Tue | Periodontal re-evaluation; clearance documented | Northside Health Center | Ambulatory |
| 7 | 2027-06-15 | Tue | Periodontal maintenance (waitlist phase) | Northside Health Center | Ambulatory |

**Total: 7 encounters** (1 transplant, 6 dental). This count is fixed and authoritative.

- **Dialysis sessions are not enumerated.** They occur every Monday, Wednesday, and Friday at the patient's dialysis facility ⚠️ facility not yet selected. Every encounter above falls on a non-dialysis day.
- **The 2027-02-05 return of clinical information is not an encounter.** It is data exchange with no patient visit.
- **The 2027-03-25 selection committee meeting is not an encounter.** The patient is not present.
- **The post-operative check on 2027-02-16 is part of Encounter 4**, not a separate encounter or a separately reported service.

### 1. Patient Resource Data

All values synthetic.

| FHIR Element | Value | System/Note |
|---|---|---|
| **Name** | Angela Brooks | Given: Angela; Family: Brooks |
| **Date of Birth** | 1968-09-12 | Age 58 |
| **Sex** | Female | `administrative-gender` |
| **MRN (UC Health)** | `AB-2027-06114` | System: `https://uchealth.example.org/fhir/mrn` (hypothetical) |
| **Chart number (Northside)** | `NS-0048821` | System: `https://chd.example.org/fhir/chart` (hypothetical) |
| **Phone** | (513) 555-0142 | Mobile |
| **Address** | 2714 Hackberry Street, Cincinnati, OH 45206 | Synthetic |
| **Language** | English | Preferred |
| **Race / Ethnicity** | Asked, declined to answer | US Core extensions; `data-absent-reason` = `asked-declined` |
| **Active** | True | |

#### Medical history sent with the referral

| Condition | ICD-10-CM | Note |
|---|---|---|
| End-stage renal disease | `N18.6` | Onset of dialysis: December 2025 |
| Dependence on renal dialysis | `Z99.2` | In-center hemodialysis, Mon/Wed/Fri mornings |
| Type 2 diabetes with diabetic chronic kidney disease | `E11.22` | HbA1c 7.4% |
| Hypertensive chronic kidney disease, stage 5 or ESRD | `I12.0` | |
| Long-term insulin use | `Z79.4` | |

**Dialysis access:** left forearm arteriovenous fistula. No blood pressure measurement or venous access on the left arm.
**Allergies:** no known drug allergies.

#### Medication list (`ODEMedicationList`)

⚠️ RxNorm codes not yet assigned; use `medicationCodeableConcept.text` until confirmed. Doses omitted deliberately.

| Medication | Purpose | Relevance to dental care |
|---|---|---|
| Insulin glargine | Diabetes | Confirm meal and insulin taken before morning visits |
| Amlodipine | Hypertension | Calcium channel blockers are associated with gingival enlargement |
| Carvedilol | Hypertension | |
| Aspirin, low dose, daily | Cardiovascular prevention | Antiplatelet; continued through dental surgery per the transplant team |
| Atorvastatin | Lipids | |
| Sevelamer carbonate | Phosphate binder | |
| Cinacalcet | Secondary hyperparathyroidism | |
| Heparin, unfractionated | Given **during dialysis sessions only** | Reason invasive care is scheduled on non-dialysis days |
| Epoetin alfa | Anemia; given at dialysis | |

No oral anticoagulant. No bisphosphonate or denosumab exposure.

### 2. Coverage Resource Data

Two `Coverage` resources, two payers.

| FHIR Element | Medicare | Ohio Medicaid |
|---|---|---|
| **Payer** | Centers for Medicare & Medicaid Services | CareSource |
| **Plan** | Original Medicare, Parts A and B (ESRD entitlement) | Ohio Medicaid managed care ⚠️ confirm program for dual-eligible members in Hamilton County |
| **Member ID** | `1EG4TE5MK73` (synthetic; CMS sample format) | `108800012345` (synthetic) |
| **Subscriber / Relationship** | Angela Brooks / self | Angela Brooks / self |
| **Period start** | 2026-03-01 (fourth month of dialysis ⚠️ confirm entitlement timing) | 2026-01-01 |
| **Status** | active | active |
| **Focal for** | Package 1 | Package 2 |

**Coverage rules exercised**

| Service group | Payer | Basis |
|---|---|---|
| Clearance exam, radiographs, extraction, root removal, re-evaluation | Medicare | Inextricably linked to transplant and to ESRD dialysis; KX + ICD-10 |
| Scaling and root planing | Medicare ⚠️ | Test objective 8 |
| Periodontal maintenance | CareSource Medicaid dental | ⚠️ Confirm coverage, frequency limit, and any prior authorization in the CareSource dental manual |

### 3. Organization Resource Data

#### UC Health — University of Cincinnati Medical Center (referring organization)

| FHIR Element | Value | System/Note |
|---|---|---|
| **Organization NPI** | 1033154026 | NPPES: University of Cincinnati Medical Center, LLC ⚠️ confirm current in NPPES |
| **CMS Certification Number** | 360003 | |
| **Address** | 234 Goodman Street, Cincinnati, OH 45219 | Hospital |
| **Kidney transplant clinic** | 3130 Highland Avenue, Cincinnati, OH 45219 | ⚠️ From a 2022 document; confirm |
| **Type** | General acute care hospital | Taxonomy `282N00000X` |
| **EHR System** | ⚠️ Believed to be Epic; not confirmed | |
| **FHIR Endpoint** | `https://fhir.uchealth.example.org/r4` | Hypothetical |

#### Cincinnati Health Department — Northside Health Center (rendering organization)

| FHIR Element | Value | System/Note |
|---|---|---|
| **Organization NPI** | 1922154327 | NPPES: City of Cincinnati, at this address ⚠️ record is old; confirm it is the NPI used for dental billing |
| **Address** | 3917 Spring Grove Avenue, Cincinnati, OH 45223 | |
| **Dental phone** | (513) 357-7610 | |
| **Type** | Federally qualified health center | Taxonomy `261QC1500X` (community health clinic) |
| **Practice management system** | ⚠️ Not confirmed | Interim FHIR server assumed for Connectathon, as in UC01 |
| **FHIR Endpoint** | `https://fhir-interim.chd.example.org/r4` | Hypothetical |

#### Medicare (payer, Package 1)

| FHIR Element | Value | System/Note |
|---|---|---|
| **Organization Name** | Centers for Medicare & Medicaid Services | |
| **Claims contractor** | ⚠️ Ohio's Part A/B Medicare Administrative Contractor; believed to be CGS Administrators, not confirmed | |

#### CareSource (payer, Package 2)

| FHIR Element | Value | System/Note |
|---|---|---|
| **Organization Name** | CareSource | Nonprofit Ohio Medicaid plan |
| **Dental payer ID (EDI)** | ⚠️ Not confirmed | |
| **Reference** | CareSource Ohio Dental Health Partner Manual | Sections on prior authorization, scaling and root planing, and extractions |

### 4. Practitioner Resource Data

All practitioners are fictional. NPIs are placeholders, not assigned to any person, and will not pass NPPES lookup.

| Name | Role | Organization | Placeholder NPI | Taxonomy |
|---|---|---|---|---|
| Elena Marsh, MD | Transplant nephrologist; referring provider | UC Health | 1000000061 | `207RN0300X` Nephrology |
| Dana Whitcomb, RN | Pre-transplant coordinator | UC Health | 1000000074 | `163W00000X` Registered nurse |
| Samuel Okafor, DDS | General dentist; rendering provider | Northside Health Center | 1000000087 | `1223G0001X` General practice dentistry |

### 5. Workflow & Service Data

#### Interaction 1 — Referral (`ODEMedicalToDentalReferral`)

| FHIR Element | Value | Notes |
|---|---|---|
| **Identifier** | `urn:ohia:referral-id` \| `REF-2027-006` | Shared by the `ServiceRequest` and the `Task` |
| **Status / Intent** | active / order | |
| **Priority** | urgent | Committee deadline |
| **Code** | *text only:* "Pre-transplant dental evaluation and clearance" | No CPT/HCPCS populated — see test objective 7 |
| **Reason codes** | `Z01.818` (pre-procedural examination); `N18.6`; `Z99.2` | ICD-10-CM, must-support in this direction |
| **Subject** | Angela Brooks | |
| **Requester** | Dr. Elena Marsh, UC Health | |
| **Performer** | Northside Health Center dental | |
| **Authored** | 2027-02-02 | |
| **Needed by** | 2027-03-25 | Selection committee date |
| **Supporting info** | Referral note (LOINC `57133-1`); conditions; `ODEMedicationList`; allergies | |
| **Tooth (`bodySite`)** | Not populated | SHOULD in this direction; the medical sender does not know the tooth |

#### Interaction 2 — Information request and response

The request is a **note on the referral Task**, not a formal order. Two practitioners already in a referral relationship are exchanging existing information.

| Element | Value |
|---|---|
| **Mechanism** | `PATCH /Task/{id}` adding `Task.note` |
| **From → To** | Dr. Okafor (Northside) → Dr. Marsh / Ms. Whitcomb (UC Health) |
| **Requested** | 2027-02-04 |
| **Content** | Dialysis schedule; anticoagulant and antiplatelet exposure; most recent hemoglobin, platelet count, INR, potassium, and HbA1c; any guidance on medication selection and on antibiotic prophylaxis |
| **Fulfilled** | 2027-02-05, via `POST /Task/{id}/$append-interim` |
| **Task effect** | Resources attached to `Task.output`; `businessStatus` = `interim-results` |

**Laboratory values returned**

| Test | LOINC | Value | Collected |
|---|---|---|---|
| Hemoglobin | `718-7` | 10.8 g/dL | 2027-02-03 (pre-dialysis) |
| Platelets | `777-3` | 182 ×10³/µL | 2027-02-03 |
| INR | `6301-6` | 1.0 | 2027-02-03 |
| Potassium | `2823-3` | 4.9 mmol/L | 2027-02-03 |
| Hemoglobin A1c | `4548-4` | 7.4 % | 2027-01-13 |

**Clinical guidance returned (narrative, `Observation.note` or the returned `DocumentReference`)** ⚠️ every item requires clinician confirmation — see Appendix 8.

- Dialysis is Monday, Wednesday, and Friday mornings. Schedule invasive dental care on non-dialysis days, preferably the day after a session.
- Heparin is given during dialysis only. No oral anticoagulant. Continue low-dose aspirin.
- Left arm: no blood pressure cuff, no venous access.
- Avoid NSAIDs. Select and dose any antibiotic or analgesic for ESRD; on dialysis days, give after the session.
- Antibiotic prophylaxis for the native fistula: ⚠️ left to the clinical reviewer and the program's protocol. This dataset records the question and a response field, and does not assert an answer.

#### Dental findings (Encounter 2, 2027-02-04)

| Finding | Detail | ICD-10-CM |
|---|---|---|
| Dentition | 28 teeth present, counting #3 as retained roots; third molars (#1, #16, #17, #32) previously removed | — |
| Periodontal status | Probing depths 5–7 mm in all sextants; generalized bleeding on probing; clinical attachment loss ≥ 5 mm; radiographic horizontal bone loss; heavy calculus | `K05.323` chronic periodontitis, generalized, severe |
| Periodontal diagnosis | Generalized periodontitis, **Stage III, Grade C** (grade modifier: diabetes with HbA1c ≥ 7.0%) | — |
| Tooth #19 | Periapical radiolucency with localized swelling; gross caries; non-restorable | `K04.7` periapical abscess without sinus |
| Tooth #3 | Retained roots below the gingiva; periapical radiolucency | `K08.3` retained dental root |
| Other | Dry mouth reported | — |

Tooth numbers use the **ADA Universal Tooth Designation System** only.

#### Procedures (`ODEDentalProcedure`)

| Date | CDT | Procedure | Site | Notes |
|---|---|---|---|---|
| 2027-02-09 | `D7210` | Surgical extraction with sectioning | Tooth 19 | Local anesthesia; local hemostatic measures and sutures |
| 2027-02-09 | `D7250` | Removal of residual roots | Tooth 3 | Same visit; opposite arch and side from #19 |
| 2027-02-16 | `D4341` | Scaling and root planing | Upper right quadrant | Teeth 2, 4–8 |
| 2027-02-16 | `D4341` | Scaling and root planing | Lower right quadrant | Teeth 25–31 |
| 2027-02-18 | `D4341` | Scaling and root planing | Upper left quadrant | Teeth 9–15 |
| 2027-02-18 | `D4341` | Scaling and root planing | Lower left quadrant | Teeth 18, 20–24 |
| 2027-06-15 | `D4910` | Periodontal maintenance | Full mouth | Three months after active therapy |

No intraoperative or post-operative complications recorded. Extraction sites were healing normally at the 2027-02-16 check.

#### ClinicalImpression (Dental Clearance)

| FHIR Element | Value |
|---|---|
| **Status** | completed |
| **Code** | *text only:* "Dental clearance for kidney transplant listing" ⚠️ no code verified |
| **Subject** | Angela Brooks |
| **Date** | 2027-03-16 |
| **Assessor** | Dr. Samuel Okafor |
| **Summary** | **Dental clearance granted for kidney transplant listing.** Sources of active oral infection identified on 2027-02-04 have been treated: tooth #19 extracted, residual roots of #3 removed, scaling and root planing completed in all four quadrants. At re-evaluation, extraction sites are healed, there is no swelling, drainage, or symptomatic tooth, probing depths are 4 mm or less at most sites with isolated 5 mm sites, and bleeding on probing is markedly reduced. |
| **Finding** | No active oral infection identified on clinical and radiographic examination |
| **Recommendations** | Periodontal maintenance every three months while waitlisted; re-examination before transplant if the wait exceeds twelve months or symptoms arise; notify the dental provider when a transplant date is known |
| **Delivery** | Attached to `Task.output` on referral `REF-2027-006`; `Task.status` = `completed` |

#### Claims-Ready Package 1 — Medical benefit (`ODEDentalClaim`)

`status: draft` · `use: claim` · `outcome: queued` · `provider`: Northside Health Center · `insurer`: Medicare (Original Medicare, Part B)
`careTeam`: 1 = Dr. Marsh (`referring`); 2 = Dr. Okafor (`rendering`, responsible) · `supportingInfo[servicefacility]`: Northside Health Center

**Diagnoses**

| Seq | ICD-10-CM | Meaning |
|---|---|---|
| 1 | `K04.7` | Periapical abscess without sinus |
| 2 | `K08.3` | Retained dental root |
| 3 | `K05.323` | Chronic periodontitis, generalized, severe |
| 4 | `Z76.82` | Awaiting organ transplant status ⚠️ one contractor's article names this code for pre-transplant dental services; confirm with the receiving payer, and confirm it applies before listing |
| 5 | `N18.6` | End-stage renal disease |
| 6 | `Z99.2` | Dependence on renal dialysis |

**Lines**

| Line | Date | CDT | Site | Modifier | Dx pointers |
|---|---|---|---|---|---|
| 1 | 2027-02-04 | `D0150` | — | KX | 4, 5, 6 |
| 2 | 2027-02-04 | `D0210` | — | KX | 4, 5, 6 |
| 3 | 2027-02-09 | `D7210` | Tooth 19 | KX | 1, 4 |
| 4 | 2027-02-09 | `D7250` | Tooth 3 | KX | 2, 4 |
| 5 | 2027-02-16 | `D4341` | Upper right quadrant | KX | 3, 4 |
| 6 | 2027-02-16 | `D4341` | Lower right quadrant | KX | 3, 4 |
| 7 | 2027-02-18 | `D4341` | Upper left quadrant | KX | 3, 4 |
| 8 | 2027-02-18 | `D4341` | Lower left quadrant | KX | 3, 4 |
| 9 | 2027-03-16 | `D0170` | — | KX | 3, 4 |

KX is carried in `item.modifier` with system `http://www.cms.gov/Medicare/Coding/HCPCSReleaseCodeSets`. Quantity is 1 on every line. Diagnosis pointers require `item.diagnosisSequence`, a base FHIR element not yet shown in the profile.

#### Claims-Ready Package 2 — Dental benefit (`ODEDentalClaim`)

`status: draft` · `use: claim` · `outcome: queued` · `provider`: Northside Health Center · `insurer`: CareSource (Ohio Medicaid dental)
`careTeam`: 1 = Dr. Okafor (`rendering`, responsible). No referring provider.

| Line | Date | CDT | Site | Modifier | Diagnosis |
|---|---|---|---|---|---|
| 1 | 2027-06-15 | `D4910` | — | none | `K05.323` — included because it is known; at the dental payer's discretion |

### 6. Clinical Codes & Mappings

**ICD-10-CM:** `N18.6`, `Z99.2`, `E11.22`, `I12.0`, `Z79.4`, `Z01.818`, `Z76.82`, `K05.323`, `K04.7`, `K08.3` — meanings as given above.
**CDT:** see Section IV.
**LOINC:** see Section IV.
**SNOMED CT:** none used. Clearance, periodontal staging, and procedure outcomes are text-only pending lookup in a SNOMED browser. UC01's SNOMED table was found unreliable; nothing is carried forward from it.
**Tooth system:** `http://terminology.hl7.org/CodeSystem/ADAUniversalToothDesignationSystem`.
**Area of oral cavity (quadrants):** ⚠️ ADA designations 10 / 20 / 30 / 40 (upper right, upper left, lower left, lower right) are from memory; confirm the values and the HL7 THO code system URI.

### 7. Timeline & Dates

| Event | Date | Day | Actor(s) | Transaction |
|---|---|---|---|---|
| Transplant evaluation; dental referral sent | 2027-02-02 | Tue | Dr. Marsh, Ms. Whitcomb | Transaction `Bundle` |
| Referral accepted and scheduled | 2027-02-02 | Tue | Northside | `Task` → `accepted` |
| Dialysis; pre-dialysis labs drawn | 2027-02-03 | Wed | Dialysis facility | — |
| Dental evaluation and radiographs | 2027-02-04 | Thu | Dr. Okafor | Encounter 2 |
| Information request | 2027-02-04 | Thu | Dr. Okafor | `Task.note` |
| Labs and guidance returned | 2027-02-05 | Fri | UC Health | `$append-interim` |
| Extraction #19; root removal #3 | 2027-02-09 | Tue | Dr. Okafor | `Task` → `in-progress` |
| Scaling and root planing, right side | 2027-02-16 | Tue | Dr. Okafor | Encounter 4 |
| Scaling and root planing, left side | 2027-02-18 | Thu | Dr. Okafor | Encounter 5 |
| Re-evaluation; clearance returned | 2027-03-16 | Tue | Dr. Okafor | `ClinicalImpression`; `Task` → `completed` |
| Medical-benefit package assembled | 2027-03-16 | Tue | Northside | `POST /ExplanationOfBenefit` |
| Selection committee approves listing | 2027-03-25 | Thu | UC Health | `CarePlan` update |
| Placed on waitlist | 2027-03-26 | Fri | UC Health | `CarePlan` update |
| Periodontal maintenance | 2027-06-15 | Tue | Dr. Okafor | Encounter 7 |
| Dental-benefit package assembled | 2027-06-15 | Tue | Northside | `POST /ExplanationOfBenefit` |

**Timeline constraints**

| Constraint | Value | Rationale |
|---|---|---|
| Clearance deadline | 2027-03-25 | Selection committee date |
| Invasive dental care | Non-dialysis days only | Intradialytic heparin; patient tolerance |
| Interval before re-evaluation | About four weeks after scaling and root planing | Allow tissue response before assessing |
| Maintenance interval | Three months | Keeps the clearance current while waitlisted |

### 8. Verification Register

**Clinical review — required before use.** This scenario was assembled from published guidance and general clinical knowledge, not written by a clinician. Suggested reviewers: a transplant nephrologist and a dentist who treats patients on dialysis (OK-CARE is the natural source).

| Item | Question for the reviewer |
|---|---|
| Sequencing | Extraction before scaling and root planing; both extractions in one visit; four-week interval to re-evaluation |
| Code selection | `D7210` for #19 and `D7250` for #3 given the findings described; `D0170` for the re-evaluation |
| Periodontal staging | Stage III, Grade C from the findings given |
| Antibiotic prophylaxis | Left open; supply the program's actual practice |
| Medication guidance | NSAID avoidance, aspirin continuation, post-dialysis dosing |
| Laboratory values | Plausibility for a stable hemodialysis patient |
| Clearance wording | Whether "no active oral infection identified" is the right standard |
| Maintenance | Three-month interval and the twelve-month re-examination trigger |

**Technical and administrative**

| Item | Status |
|---|---|
| Organization NPIs (UC Health, Northside) | ⚠️ From third-party NPI directories; confirm in NPPES |
| UC Health transplant clinic address; EHR vendor | ⚠️ Unconfirmed |
| Northside practice management system; in-house surgical scope | ⚠️ Unconfirmed. If surgical extractions are referred out, add a dental-to-dental leg |
| Patient's dialysis facility | ⚠️ Not selected |
| LOINC codes; area-of-oral-cavity codes | ⚠️ Confirm |
| CDT 2027 descriptors | ⚠️ Confirm against the licensed manual |
| `Z76.82` usage | ⚠️ Contractor-specific; confirm |
| Ohio Medicare Administrative Contractor | ⚠️ Confirm |
| Health center billing of inextricably linked dental services to Medicare | ⚠️ Unconfirmed |
| Ohio's 2026 program for dual-eligible members | ⚠️ May change which plans this patient could realistically hold |
| CareSource dental payer ID, routing, `D4910` coverage | ⚠️ Confirm in the plan manual |
| Medicare entitlement start date logic | ⚠️ Confirm |

### 9. Sources

- KDIGO Clinical Practice Guideline on the Evaluation and Management of Candidates for Kidney Transplantation (2020), Rec. 10.4.1
- OK-CARE referral-practice survey, as reported by Healio from ASN Kidney Week (October 2026)
- Gudsoorkar et al., "Bridging systems: oral-kidney connections," BMC Nephrology (2026)
- CMS, Medicare Dental Coverage (cms.gov/medicare/coverage/dental)
- CMS Medicare Coverage Database, Billing and Coding: Dental Services (A59449)
- "Evaluating Barriers to Kidney Transplantation in the United States" (national Epic Cosmos study)
- ADA News, "67 changes coming to CDT 2027"
- CareSource Ohio Dental Health Partner Manual
- Noridian and other Medicare contractor guidance on the KX modifier for dental services

---

*This dataset is a test and validation vehicle for the Oral Health Data Exchange (ODE) Implementation Guide, under development through HL7 and sponsored by the PIE Work Group (PSS-2714). It is intended for connectathon and interoperability testing only.*
