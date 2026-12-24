# CMS Connectathon — Dental Interoperability Test Dataset
## Use Case UC05: Oral Appliance Therapy for Obstructive Sleep Apnea
### Sleep Medicine → Dental Referral → Prior Authorization → Delivery and Billing → Closed Loop | Florida

---

## Table of Contents

- [Section I: Business Overview](#section-i-business-overview)
- [Section II: Narrative-to-Standards Mapping](#section-ii-narrative-to-standards-mapping)
- [Section III: Technical Overview](#section-iii-technical-overview)
  - [Implementation Guides](#implementation-guides)
  - [Key FHIR Resources Exercised](#key-fhir-resources-exercised)
  - [Cross-Cutting Test Objectives](#cross-cutting-test-objectives)
- [Section IV: EDI Transactions](#section-iv-edi-transactions)
  - [EDI Transactions in Scope](#edi-transactions-in-scope)
  - [Dental and Medical Codes for One Appliance](#dental-and-medical-codes-for-one-appliance)
  - [LOINC Codes in Scope](#loinc-codes-in-scope)
- [Appendix: Data](#appendix-data)
  - [Encounters](#0-encounters)
  - [Patient](#1-patient-resource-data)
  - [Coverage](#2-coverage-resource-data)
  - [Organizations](#3-organization-resource-data)
  - [Practitioners](#4-practitioner-resource-data)
  - [Workflow and Services](#5-workflow--service-data)
  - [Clinical Codes](#6-clinical-codes--mappings)
  - [Timeline](#7-timeline--dates)
  - [Open Items](#8-open-items)

**Where to go next:** the four [interactions](interactions/README.md) break this story into parts that can be tested. The [companion guide](../../companion-guides/UC05-companion-guide.md) tells a developer which files to load, including how to test one part only. The [readiness checklist](../../companion-guides/UC05-readiness-checklist.md) is for checking yourself before the event.

---

## Section I: Business Overview

Maya Torres is a 44-year-old woman in Jacksonville, Florida. She is covered by a 2026 **Florida Blue myBlue HMO** plan that she bought for herself on the Marketplace. She has high blood pressure and obesity, wakes with headaches, and is sleepy during the day.

Her primary care physician, **Dr. Elena Ruiz** at Riverbend Family Health, scores her 5 on the STOP-Bang sleep apnea screen and refers her to **Dr. Priya Nanduri**, a sleep physician at River City Sleep Medicine.

Dr. Nanduri orders a **home sleep apnea test**. It shows **moderate obstructive sleep apnea** (`ICD-10-CM: G47.33`):

| Finding | Value |
|---|---|
| Respiratory event index (REI) | 22.6 events per hour |
| Lowest oxygen saturation | 83% |
| Epworth Sleepiness Scale | 15 |

The usual first treatment is a machine that keeps the airway open with air pressure (PAP). Maya tries one for three weeks and cannot tolerate it: the mask makes her feel shut in, leaks air and irritates her face. The machine's own record agrees. She used it on **9 of 21 nights**, and for more than four hours on only **3**.

Maya would prefer an **oral appliance**, a custom device worn at night that holds the lower jaw forward. Dr. Nanduri orders one. **This is where the story reaches the dentist, and where the testing starts.**

As Dr. Nanduri signs the order, her system asks the plan what it requires. The answer: prior authorization, under the **medical** benefit for equipment, not a dental benefit. One of the required documents can only come from a dentist: an assessment that Maya's mouth and jaw can support the device.

Dr. Nanduri refers Maya to **Dr. Daniel Mercer** at First Coast Dental Sleep Center. The order, the sleep study, the PAP record and the coverage travel with the referral, so nobody has to ask Maya for them.

**The dentist does not diagnose sleep apnea.** That is the physician's work and it is done. Dr. Mercer answers a different question: is Maya a safe candidate for this device? He examines her teeth, gums and jaw, takes a panoramic radiograph and scans her mouth. His conclusion:

> Patient is dentally appropriate for a custom titratable mandibular advancement device. No active periodontal infection. No unstable dentition. No TMJ contraindication. Adequate protrusive range for titration. Proceed with custom appliance pending medical/DME authorization.

That was the missing piece. Dr. Mercer's practice sends the prior authorization request with the physician's evidence and its own. The plan approves it the next morning, and Maya's app tells her: *"Oral appliance approved — ready for fabrication."*

**Only then** does the practice send the scans to SunCoast Oral Appliance Lab. Maya receives the appliance on April 6. Over the next six weeks Dr. Mercer moves the jaw position forward in three small steps, from 4.0 to 6.5 mm.

The practice did dental work, but the bill goes to a **medical** plan. In the dentist's record the appliance has a dental code (`D9947`). On the claim it has a medical equipment code (`E0486`). It is one device and must be paid once.

By May 18 Maya sleeps better and is less sleepy. Dr. Mercer reports this to Dr. Nanduri. The dental work is finished, and Maya's app says so. The referral itself stays open, because nobody has measured the result yet. Dr. Nanduri orders a second sleep test, this time with the appliance in place:

| | Before | With the appliance |
|---|---|---|
| Respiratory event index | 22.6 per hour | **7.8 per hour** |
| Lowest oxygen saturation | 83% | **90%** |

The treatment works. Mild sleep apnea remains, so Dr. Nanduri keeps Maya on the appliance with a yearly check. Dr. Nanduri records the outcome and closes the referral.

### What is real and what is not

- All people and both practices are fictional. The practices use real Jacksonville addresses only so that the geography makes sense.
- Florida Blue is a real company. **Its coverage rules, prices, network status and decisions here are invented for testing** and are not its policy.
- The clinical content has not been reviewed by a sleep physician or a dentist.

---

## Section II: Narrative-to-Standards Mapping

| What Happens (Business Language) | Implementation Guide / Standard | Key Transaction | Interaction |
|---|---|---|---|
| **Check requirements:** the sleep physician signs the appliance order and the plan says what it needs. | Da Vinci CRD | CDS Hook (`order-sign`) from the sleep EHR for `E0486` | 1 |
| **Refer to the dentist:** the order, sleep study and PAP record go with the referral. | ODE (under development) / US Core | `ServiceRequest` (medical-to-dental referral) and its `Task` | 1 |
| **Tell Maya:** the referral was sent. | FHIR Subscriptions Backport | Notification on the referral `Task` | 1 |
| **Accept the referral.** | ODE / HL7 Clinical Order Workflows (COW) | The same `Task`, now `accepted`, with Dr. Mercer as owner | 2 |
| **Assess the candidate:** the dentist examines, takes a radiograph and scans. | US Core / ODE | `Encounter`, eight `Observation`s, `DiagnosticReport`, `ImagingStudy`, `DocumentReference` | 2 |
| **Complete the plan's form** with answers from both offices. | Da Vinci DTR | `Questionnaire` → `QuestionnaireResponse` | 2 |
| **Ask for authorization and get an answer.** | Da Vinci PAS | `Claim` (`use: preauthorization`) → `ClaimResponse` | 2 |
| **Tell Maya:** the appliance is approved. | FHIR Subscriptions Backport | Notification on the referral `Task` (`pa-approved`) | 2 |
| **Make the appliance:** the lab receives the scans, after approval only. | FHIR R4 (no profile) | `ServiceRequest` and `Task` to the lab; `Device` | 3 |
| **Deliver and adjust it.** | US Core | `Procedure` (`D9947`, then `D9948` three times), `SupplyDelivery` | 3 |
| **Prepare the bill:** a dental service on a medical claim. | OHIA claims-sharing package, derived from CARIN Blue Button | `ExplanationOfBenefit` without amounts, `E0486` beside `D9947` | 3 |
| **The plan pays**, and Maya can see it. | CARIN Blue Button (patient access) | `Claim`, `ClaimResponse`, `ExplanationOfBenefit` with amounts | 3 (optional) |
| **Report to the physician and finish the dental work.** | US Core (records inside); ODE / COW | `Communication` carrying a `DiagnosticReport`; the `Task` is `completed` by the dental practice | 4 |
| **Tell Maya:** the dental treatment is complete. | FHIR Subscriptions Backport | Notification on the referral `Task` (`outcome-final`) | 4 |
| **Test again and close the referral.** | US Core / ODE / COW | Second sleep test, `ClinicalImpression`; the physician completes the `ServiceRequest` | 4 |
| **Tell Maya:** the referral is complete. | FHIR R4 Subscription | Notification on the `ServiceRequest` | 4 |

---

## Section III: Technical Overview

UC05 moves a patient from medicine to dentistry and back. What makes it different from the other use cases:

- **The evidence for one authorization comes from two professions.** Neither office can complete the request alone.
- **A dental service is paid by a medical plan**, as equipment.
- **The work and the referral end on different days.** The dentist finishes on May 18. The physician closes the referral on May 25, on a measured result.

### Implementation Guides

| Implementation Guide | Purpose in This Use Case |
|---|---|
| **US Core** | Patient, coverage, conditions, results, documents, procedures |
| **Oral Health Data Exchange (ODE)**, under development | The medical-to-dental referral, its `Task` and status codes, and the dental findings |
| **Da Vinci CRD** | Tells the sleep physician about the authorization and its documents while signing the order |
| **Da Vinci DTR** | The plan's form for `E0486`: 18 questions, answered from both offices' records |
| **Da Vinci PAS** | The authorization request and the decision |
| **FHIR Subscriptions Backport** | Maya's notifications |
| **SMART App Launch** | Opens the DTR form; signs Maya in to her app |
| **CARIN Blue Button** | What Maya sees of the paid claim. The fixtures declare no CARIN profile |

**Not in this use case:** a FHIR directory search, a health information exchange, HL7 v2 messages. Whether the sleep practice would send the referral as IHE 360X is an [open item](#8-open-items).

### Key FHIR Resources Exercised

| FHIR Resource | Profile declared | Purpose in This Use Case |
|---|---|---|
| `Patient`, `Coverage`, `PractitionerRole`, `Organization` | US Core | Who is involved and who pays |
| `Condition` | US Core | Sleep apnea (by the physician), high blood pressure, obesity |
| `ServiceRequest` (referral) | ODE medical-to-dental referral | Asks the dentist to assess and treat |
| `ServiceRequest` (order) | none | The physician's order for the appliance, `E0486` |
| `Task` | ODE referral task, built on the COW coordination task | Where the referral stands |
| `Observation` | US Core, most also ODE | Sleep results, PAP use, dental findings, progress |
| `DiagnosticReport` | US Core note (sleep tests); none (dental) | Sleep tests, readiness assessment, treatment update |
| `DocumentReference` | US Core and ODE referral document | PDF reports and scan files, by link |
| `ImagingStudy` | none | The panoramic radiograph: description and link, no image inside |
| `Questionnaire`, `QuestionnaireResponse` | none | The plan's form and the answers |
| `Claim`, `ClaimResponse` (authorization) | Da Vinci PAS | The request and the approval |
| `Claim`, `ClaimResponse`, `ExplanationOfBenefit` (payment) | none | The medical claim and its payment |
| `ExplanationOfBenefit` (claims sharing) | none | The billing package without amounts |
| `Device`, `SupplyDelivery` | none | The appliance: lot, serial number, delivery |
| `Procedure` | US Core | Sleep tests, placement, three adjustments |
| `Communication` | none | The dentist's report to the physician |
| `ClinicalImpression` | none | The physician's conclusion that the treatment works |
| `Consent`, `CareTeam`, `Subscription`, `Provenance` | see the companion guide | Permission, team, notifications, who sent what |

### Cross-Cutting Test Objectives

1. **Requirements reach the physician in time.** The plan's answer names the dental assessment before the referral leaves, so the referral can ask for it.
2. **Nothing is typed twice.** The dentist's request reuses the physician's evidence by reference.
3. **Two professions, one request.** The plan can tell who ordered, who assessed and who bills.
4. **Roles stay clear.** The diagnosis is the physician's. No dental record in this use case makes one.
5. **Approval comes before fabrication.** The lab order points to the approval.
6. **One device, two code systems, one payment.** `D9947` and `E0486` describe the same appliance. `D9948` never becomes a paid line.
7. **Each side closes its own part.** The dental practice completes the one `Task` with its update. The physician completes the `ServiceRequest` after the second sleep test. See [how the referral follows COW](../../companion-guides/UC05-companion-guide.md#3-how-the-referral-follows-clinical-order-workflows-cow).
8. **Maya hears about milestones, not about office traffic.**

---

## Section IV: EDI Transactions

### EDI Transactions in Scope

No X12 file is included in the test data. This table says what the FHIR content stands for.

| X12 Transaction | Used for | Scope Note |
|---|---|---|
| **278** | Prior authorization | Not used. Da Vinci PAS carries the request and the answer |
| **837P** | The professional medical claim for `E0486` | Made from the claims-sharing package by a billing system. Not included |
| **835** | Payment | Not included. `claimresponse-e0486-medical-adjudicated.json` shows the result in FHIR |
| **837D** | Dental claim | Not used. The plan pays under the medical benefit |

### Dental and Medical Codes for One Appliance

| Where | Code | Meaning in this use case |
|---|---|---|
| Dental record | `D9947` | Custom appliance placed (April 6) |
| Dental record | `D9948` | Adjustment (April 20, May 4, May 18). Recorded, not billed separately |
| Order, authorization, claim | `E0486` | The same custom appliance, as medical equipment |

### LOINC Codes in Scope

| LOINC Code | Used for |
|---|---|
| `18748-4` | Type of the panoramic radiograph report |
| `59284-0` | Category of the consent |
| *(none found)* | **REI.** The code is text only: LOINC 2.83 has no code for the respiratory event index |

The lowest oxygen saturation of the night, the PAP nights and the dental candidacy findings use codes of this use case (`https://uc05.ohia.example.org/…`), because no fitting standard code was verified. The Epworth score is text only. **These gaps are findings to report, not mistakes to correct silently.**

---

## Appendix: Data

Every value here is in the files under [`fhir-resources/purpose-built/uc05-sleep-apnea/`](../../fhir-resources/purpose-built/uc05-sleep-apnea/) or [`fhir-resources/durable/`](../../fhir-resources/durable/).

### 0. Encounters

| # | Date | Encounter | Where | Interaction |
|---|---|---|---|---|
| 1 | 2026-03-13 | Sleep follow-up: PAP not tolerated, appliance ordered | River City Sleep Medicine | 1 |
| 2 | 2026-03-18 | Dental assessment for an oral appliance | First Coast Dental Sleep Center | 2 |
| 3 | 2026-04-06 | Appliance delivered and placed | First Coast Dental Sleep Center | 3 |
| 4 | 2026-04-20 | Adjustment 1 | First Coast Dental Sleep Center | 3 |
| 5 | 2026-05-04 | Adjustment 2 | First Coast Dental Sleep Center | 3 |
| 6 | 2026-05-18 | Adjustment 3 | First Coast Dental Sleep Center | 3 |

**Total: 6 encounters with a file.** The primary care visit, the first sleep visit and the review on May 25 are part of the story but have no `Encounter`. The two sleep tests are `Procedure`s: they happen at home.

### 1. Patient Resource Data

| FHIR Element | Value | Note |
|---|---|---|
| **Name** | Maya Torres | |
| **Date of Birth** | 1981-09-18 | Age 44 |
| **Sex** | Female | |
| **Record number, sleep practice** | `MAYA-SLP-260031` | |
| **Record number, dental practice** | `MAYA-DEN-260144` | Two practices, two numbers, one patient |
| **Phone** | 904-555-0164 | |
| **Email** | maya.torres@example.org | |
| **Address** | 7824 Cypress Hammock Drive, Jacksonville, FL 32256 | |
| **Language** | English | |
| **Race, ethnicity** | Asked, declined to answer | |

### 2. Coverage Resource Data

| FHIR Element | Value | Note |
|---|---|---|
| **Payer** | Health Options, Inc. DBA Florida Blue HMO | Test payer |
| **Plan** | 2026 Florida Blue myBlue HMO — UC05 Test Plan | Individual Marketplace HMO |
| **Member ID** | `MYB-2605-884219` | Invented |
| **Policy number** | `FLMKT-2026-441870` | Invented |
| **Subscriber** | Maya Torres (self) | |
| **Period** | 2026-01-01 to 2026-12-31 | |

**The plan's rules for `E0486` (invented for testing)**

| Rule | Value |
|---|---|
| Benefit | Medical equipment, not dental |
| Prior authorization | Required |
| Documents | Sleep study; REI, AHI or RDI; diagnosis `G47.33`; physician's order; PAP intolerance or preference; dental assessment; identity of the providers; treatment plan |
| Referral and network | Referral chain from primary care, and a dental sleep provider in the network |

### 3. Organization Resource Data

| Organization | Role | NPI (test number) | Address |
|---|---|---|---|
| Riverbend Family Health — Mandarin | Primary care | 2900000144 | 10601 San Jose Blvd, Suite 1401, Jacksonville, FL 32257 |
| River City Sleep Medicine | Refers and orders | 2900000136 | 4500 San Pablo Rd S, Jacksonville, FL 32224-1865 |
| First Coast Dental Sleep Center | Assesses, treats and bills | 2900000128 | 12276 San Jose Blvd, Suite 720, Jacksonville, FL 32223-8674 |
| SunCoast Oral Appliance Lab | Makes the appliance | none | Jacksonville, FL. No street address, on purpose |
| Florida Blue HMO | Payer | none: payers have no NPI | Jacksonville, FL |

### 4. Practitioner Resource Data

| Practitioner | Role in the story | NPI (test number) | Specialty code (NUCC) |
|---|---|---|---|
| Dr. Elena Ruiz, MD | Primary care physician | 2100000167 | `207Q00000X` |
| Dr. Priya Nanduri, MD | Sleep physician: diagnoses, orders, judges the result | 2100000159 | `207RS0012X` |
| Dr. Daniel Mercer, DMD | Dentist: assesses, delivers, adjusts | 2100000142 | `1223G0001X` |

### 5. Workflow & Service Data

#### The referral

| FHIR Element | Value |
|---|---|
| **Shared number** (`urn:ohia:referral-id`) | `REF-2026-UC05-001` |
| **Asked for** | Dental candidacy evaluation and treatment for custom oral appliance therapy |
| **From / to** | Dr. Nanduri / Dr. Mercer |
| **Date** | 2026-03-13 |
| **Reason** | Sleep apnea (`G47.33`) |
| **Goes with it** | Sleep test and its report, REI, lowest oxygen, Epworth score, PAP record, PAP intolerance, the appliance order |

#### Dental assessment, March 18

| Finding | Result |
|---|---|
| Active periodontal infection | No |
| Unstable dentition | No |
| TMJ contraindication | No |
| Protrusive range adequate | Yes |
| Appliance retention adequate | Yes |
| Periodontal status | Stable |
| Missing teeth | No pattern that compromises retention |
| Range of motion | Adequate for titration |

#### Prior authorization

| FHIR Element | Value |
|---|---|
| **Request** | `PA-REQ-UC05-260319-001`, 2026-03-19 |
| **Decision** | Approved, 2026-03-20: one custom appliance |
| **Authorization number** | `AUTH-UC05-E0486-260320` |
| **Valid** | 2026-03-20 to 2026-06-30 |

#### The appliance

| FHIR Element | Value |
|---|---|
| **Made by** | SunCoast Oral Appliance Lab; ordered 2026-03-23, made 2026-04-01 |
| **Lot / serial** | `SCOAL-260401-17` / `UC05-MAD-000184` |
| **Delivered** | 2026-04-06 |
| **Jaw position after each visit** | 4.0 mm, 5.5 mm, 6.5 mm |

#### The medical claim (optional files)

| | Amount |
|---|---:|
| Billed | $1,850.00 |
| Allowed | $1,400.00 |
| Plan pays | $1,120.00 |
| Maya pays | $280.00 |

### 6. Clinical Codes & Mappings

| Code | System | Meaning here | Whose record |
|---|---|---|---|
| `G47.33` | ICD-10-CM | Obstructive sleep apnea | Physician; on the claims |
| `I10` | ICD-10-CM | High blood pressure | Medical history |
| `E66.9` | ICD-10-CM | Obesity | Medical history |
| `95806` | CPT | Home sleep apnea test | Physician |
| `E0601` | HCPCS | PAP machine (the three-week trial) | Physician |
| `E0486` | HCPCS | Custom oral appliance | Order, authorization, claim |
| `D0330` | CDT | Panoramic radiograph | Dentist |
| `D9947` | CDT | Appliance placed | Dentist |
| `D9948` | CDT | Appliance adjusted | Dentist |

Dentists do not assign diagnosis codes. On the dental practice's claims, `G47.33` comes from the physician's referral.

### 7. Timeline & Dates

Local time in Jacksonville.

| Date | Time | Event | Interaction |
|---|---|---|---|
| 2026-02-03 | — | Primary care refers Maya to sleep medicine | background |
| 2026-02-12 | — | Epworth score 15; home sleep test ordered | background |
| 2026-02-14 | 22:15 | Home sleep test, until 06:10 | background |
| 2026-02-18 | 08:30 | Result: moderate sleep apnea. PAP ordered | background |
| 2026-02-20 to 03-12 | — | PAP trial, 21 nights | background |
| 2026-03-13 | 09:00 | Follow-up visit; appliance ordered | 1 |
| 2026-03-13 | 09:30 | **Referral sent** | 1 |
| 2026-03-16 | 10:00 | Dental practice accepts the referral (date chosen for testing) | 2 |
| 2026-03-18 | 14:00 | Dental assessment | 2 |
| 2026-03-18 | 15:05 | Readiness report issued | 2 |
| 2026-03-19 | 10:20 | Prior authorization request | 2 |
| 2026-03-20 | 09:12 | **Approved** | 2 |
| 2026-03-23 | 08:30 | Order to the lab | 3 |
| 2026-04-01 | 15:45 | Appliance finished | 3 |
| 2026-04-06 | 13:30 | **Appliance delivered** | 3 |
| 2026-04-07 | 08:55 | Billing package; claim at 09:00 | 3 |
| 2026-04-20, 05-04, 05-18 | 10:00 | Adjustments | 3 |
| 2026-04-21 | 07:30 | Claim paid (payment dated 04-22) | 3 |
| 2026-05-18 | 11:02 | **Dentist reports to the physician; dental work complete** | 4 |
| 2026-05-19 | — | Second sleep test ordered | 4 |
| 2026-05-23 | 22:10 | Second sleep test, until 06:05 | 4 |
| 2026-05-25 | 08:20 | Result: 7.8 events per hour | 4 |
| 2026-05-25 | 09:11 | **Physician closes the referral** | 4 |

### 8. Open Items

| # | Item | What it means for a tester |
|---|---|---|
| 1 | **How the referral travels is not decided.** The files are FHIR. In UC01 and UC08 a medical practice may send IHE 360X instead, through the bridge. UC05 has no 360X message | Test with FHIR |
| 2 | **No step for "scheduled".** | There is no file for the appointment |
| 3 | **The plan's answer at `order-sign` has no sample file.** The rule and the service description are there | Write your own card from the rule |
| 4 | **Amounts of zero** in the authorization request and approval are placeholders, not prices | Do not test on them |

---

*This dataset is a test vehicle for the Oral Health Data Exchange (ODE) Implementation Guide. It is for Connectathon and interoperability testing only.*
