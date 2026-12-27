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

See also: [interactions](interactions/README.md), [companion guide](../../companion-guides/UC05-companion-guide.md), [readiness checklist](../../companion-guides/UC05-readiness-checklist.md).

---

## Section I: Business Overview

Maya Torres is a 44-year-old woman (DOB: 09/18/1981) in Jacksonville, Florida, with hypertension (`ICD-10: I10`) and obesity (`E66.9`, BMI 36). She reports loud snoring, morning headaches and daytime sleepiness. Apneas have been witnessed during sleep. She has a 2026 Florida Blue myBlue HMO individual Marketplace plan.

Her PCP, Dr. Elena Ruiz, documents a STOP-Bang score of 5 (high risk) and refers her to Dr. Priya Nanduri at River City Sleep Medicine. Dr. Nanduri orders an unattended home sleep apnea test (HSAT):

| Finding | Value |
|---|---|
| Diagnosis | Obstructive sleep apnea, moderate (`G47.33`) |
| Respiratory event index (REI) | 22.6 events/hour |
| Oxygen nadir | 83% |
| Epworth Sleepiness Scale | 15 |

Dr. Nanduri starts Maya on APAP. After three weeks she cannot tolerate it because of mask claustrophobia, air leak and facial irritation. The adherence download shows use on 9 of 21 nights, with 3 nights over four hours. Dr. Nanduri documents PAP intolerance and reviews alternatives. Maya prefers oral appliance therapy.

Dr. Nanduri orders a custom titratable mandibular advancement device (`E0486`). At order signing, Florida Blue returns that prior authorization is required under the medical DME benefit. The required documentation includes the sleep study, PAP intolerance, the physician order and a dental candidacy assessment.

Dr. Nanduri refers Maya to Dr. Daniel Mercer at First Coast Dental Sleep Center. The sleep study, PAP adherence report, appliance order and coverage are sent with the referral. The practice accepts it on March 16.

The dentist does not diagnose OSA. The dentist determines whether Maya is a safe oral-appliance candidate.

On March 18 Dr. Mercer reviews dentition, periodontal status, TMJ history, mandibular range of motion, missing teeth, and ability to retain a mandibular advancement device (`D0150`). He takes a panoramic radiograph (`D0330`) and digital intraoral scans. The assessment:

> Patient is dentally appropriate for a custom titratable mandibular advancement device. No active periodontal infection. No unstable dentition. No TMJ contraindication. Adequate protrusive range for titration. Proceed with custom appliance pending medical/DME authorization.

Dr. Mercer's practice submits the prior authorization with documentation from both practices. Florida Blue approves it on March 20. The practice then sends the scans to SunCoast Oral Appliance Lab for fabrication.

Dr. Mercer delivers the appliance on April 6 (`D9947`) and titrates it at three visits (`D9948`), from 4.0 mm to 6.5 mm of protrusion. The practice bills the appliance to Maya's medical plan as `E0486`.

On May 18 Maya reports improved sleep and reduced daytime sleepiness, and titration is stable. Dr. Mercer sends a treatment update to Dr. Nanduri, who orders a repeat HSAT with the appliance in place:

| | February 14 | May 23 |
|---|---|---|
| REI | 22.6 events/hour | 7.8 events/hour |
| Oxygen nadir | 83% | 90% |

Mild residual OSA remains. On May 25 Dr. Nanduri documents that treatment is effective, continues oral appliance therapy with annual follow-up, and closes the referral.

### Test Data Notes

- Patient, practitioners, practices and lab are fictional. The practices use real Jacksonville addresses.
- Florida Blue is a real company. Its coverage rules, prices, network status and decisions here are synthetic.
- Clinical content needs clinician review before use.

---

## Section II: Narrative-to-Standards Mapping

| Interaction | What Happens | Standard | Key Transaction |
|---|---|---|---|
| I1 | Dr. Nanduri signs the appliance order; the payer returns its requirements | Da Vinci CRD | CDS Hook (`order-sign`) for `E0486` |
| I1 | Dr. Nanduri refers Maya for candidacy evaluation and treatment | ODE (under development) / US Core | `ServiceRequest`, `Task` |
| I1 | Maya is notified that the referral was sent | Subscriptions Backport | `Task` (`referral-sent`) |
| I2 | First Coast accepts the referral | ODE / HL7 Clinical Order Workflows (COW) | `Task` → `accepted` |
| I2 | Dr. Mercer examines Maya and documents candidacy | ODE / US Core | `Encounter`, `Procedure` (`D0150`), `Observation`, `DiagnosticReport`, `ImagingStudy`, `DocumentReference` |
| I2 | The practice completes the payer's form | Da Vinci DTR | `Questionnaire`, `QuestionnaireResponse` |
| I2 | The practice submits the prior authorization; Florida Blue approves | Da Vinci PAS | `Claim` (PA), `ClaimResponse` |
| I2 | Maya is notified of the approval | Subscriptions Backport | `Task` (`pa-approved`) |
| I3 | The lab fabricates the appliance | FHIR R4 | `ServiceRequest`, `Task`, `Device` |
| I3 | Dr. Mercer delivers and titrates the appliance | US Core | `Procedure` (`D9947`, `D9948` × 3), `SupplyDelivery` |
| I3 | The practice prepares the claims-sharing package | OHIA claims sharing, derived from CARIN Blue Button | `ExplanationOfBenefit` without amounts |
| I3 (optional) | Florida Blue adjudicates the medical claim | CARIN Blue Button (patient access) | `Claim`, `ClaimResponse`, `ExplanationOfBenefit` |
| I4 | Dr. Mercer sends the treatment update and completes the dental work | ODE / COW | `Communication`, `DiagnosticReport`; `Task` → `completed` |
| I4 | Maya is notified that dental treatment is complete | Subscriptions Backport | `Task` (`outcome-final`) |
| I4 | Dr. Nanduri repeats the HSAT, documents the outcome and closes the referral | US Core / COW | `DiagnosticReport`, `ClinicalImpression`; `ServiceRequest` → `completed` |
| I4 | Maya is notified that the referral is complete | FHIR R4 Subscription | `ServiceRequest` (`completed`) |

---

## Section III: Technical Overview

This use case tests a medical-to-dental referral, a prior authorization that needs documentation from both practices, and a dental device billed as medical DME.

### Implementation Guides

| Implementation Guide | Purpose in This Use Case |
|---|---|
| **US Core** | Patient, coverage, conditions, results, documents, procedures |
| **Oral Health Data Exchange (ODE)**, under development | The medical-to-dental referral, its `Task` and status codes, and the dental findings |
| **Da Vinci CRD** | Prior authorization and documentation requirements at order signing |
| **Da Vinci DTR** | Payer form for `E0486` (18 questions) |
| **Da Vinci PAS** | Prior authorization request and decision |
| **FHIR Subscriptions Backport** | Patient notifications |
| **SMART App Launch** | DTR launch; patient app authorization |
| **CARIN Blue Button** | Patient access to the paid claim. The files declare no CARIN profile |

**Out of scope:** provider directory search, health information exchange, HL7 v2, IHE 360X (see [open items](#8-open-items)).

### Key FHIR Resources Exercised

| FHIR Resource | Profile declared | Purpose in This Use Case |
|---|---|---|
| `Patient`, `Coverage`, `PractitionerRole`, `Organization` | US Core | Patient, plan, practitioners, practices |
| `Condition` | US Core | OSA, hypertension, obesity |
| `ServiceRequest` (referral) | ODE medical-to-dental referral | Candidacy evaluation and treatment |
| `ServiceRequest` (order) | none | Appliance order, `E0486` |
| `Task` | ODE referral task, built on the COW coordination task | Referral status |
| `Observation` | US Core, most also ODE | Sleep study results, PAP use, dental findings, treatment response |
| `DiagnosticReport` | US Core note (HSAT); none (dental) | HSAT, readiness assessment, treatment update |
| `DocumentReference` | US Core and ODE referral document | Reports and scans, by link |
| `ImagingStudy` | none | Panoramic radiograph (metadata and link) |
| `Questionnaire`, `QuestionnaireResponse` | none | Payer form |
| `Claim`, `ClaimResponse` (authorization) | Da Vinci PAS | Request and approval |
| `Claim`, `ClaimResponse`, `ExplanationOfBenefit` (payment) | none | Medical claim and adjudication |
| `ExplanationOfBenefit` (claims sharing) | none | Claims-sharing package |
| `Device`, `SupplyDelivery` | none | Appliance, lot and serial number, delivery |
| `Procedure` | US Core | HSAT, dental exam, placement, titration |
| `Communication` | none | Treatment update |
| `ClinicalImpression` | none | Treatment effectiveness |
| `Consent`, `CareTeam`, `Subscription`, `Provenance` | see the companion guide | Consent, care team, notifications, authorship |

### Cross-Cutting Test Objectives

1. Payer requirements are returned at order signing, before the referral is sent.
2. The prior authorization references the sleep practice's documentation without re-entry.
3. The payer can identify the ordering physician, the rendering dentist and the billing practice.
4. Fabrication starts after approval.
5. `D9947` and `E0486` describe one appliance and produce one claim line.
6. The dental practice completes the `Task`; the referring physician completes the `ServiceRequest`. See [referral workflow](../../companion-guides/UC05-companion-guide.md#3-referral-workflow-cow).
7. Maya is notified at four points: referral sent, authorization approved, dental treatment complete, referral complete.

---

## Section IV: EDI Transactions

### EDI Transactions in Scope

No X12 files are included.

| X12 Transaction | Used for | Scope Note |
|---|---|---|
| **278** | Prior authorization | Out of scope. Replaced by Da Vinci PAS |
| **837P** | Medical claim for `E0486` | Out of scope. Generated from the claims-sharing package |
| **835** | Payment | Out of scope. See `claimresponse-e0486-medical-adjudicated.json` |
| **837D** | Dental claim | Out of scope. The appliance is covered under the medical benefit |

### Dental and Medical Codes for One Appliance

| Where | Code | Meaning in this use case |
|---|---|---|
| Dental record | `D0150` | Dental exam (March 18). Not billed in this use case |
| Dental record | `D9947` | Appliance delivery and placement (April 6) |
| Dental record | `D9948` | Titration (April 20, May 4, May 18). Not billed separately |
| Order, authorization, claim | `E0486` | Custom appliance as DME |

### LOINC Codes in Scope

| LOINC Code | Used for |
|---|---|
| `18748-4` | Type of the panoramic radiograph report |
| `59284-0` | Category of the consent |
| `39156-5` | BMI |
| *(none found)* | REI. Text only; LOINC 2.83 has no code |

Oxygen nadir, PAP nights and the dental candidacy findings use local codes (`https://uc05.ohia.example.org/…`); no standard code was verified. The Epworth score, STOP-Bang score and witnessed apnea are text only.

---

## Appendix: Data

Source: [`fhir-resources/purpose-built/uc05-sleep-apnea/`](../../fhir-resources/purpose-built/uc05-sleep-apnea/) or [`fhir-resources/durable/`](../../fhir-resources/durable/).

### 0. Encounters

| # | Date | Encounter | Where | Interaction |
|---|---|---|---|---|
| 1 | 2026-03-13 | Sleep follow-up: PAP intolerance, appliance order | River City Sleep Medicine | 1 |
| 2 | 2026-03-18 | Oral appliance candidacy evaluation | First Coast Dental Sleep Center | 2 |
| 3 | 2026-04-06 | Appliance delivery | First Coast Dental Sleep Center | 3 |
| 4 | 2026-04-20 | Titration 1 | First Coast Dental Sleep Center | 3 |
| 5 | 2026-05-04 | Titration 2 | First Coast Dental Sleep Center | 3 |
| 6 | 2026-05-18 | Titration 3 | First Coast Dental Sleep Center | 3 |

The PCP visit, initial sleep visit and May 25 review have no `Encounter`. Both HSATs are `Procedure`s.

### 1. Patient Resource Data

| FHIR Element | Value | Note |
|---|---|---|
| **Name** | Maya Torres | |
| **Date of Birth** | 1981-09-18 | Age 44 |
| **Sex** | Female | |
| **Record number, sleep practice** | `MAYA-SLP-260031` | |
| **Record number, dental practice** | `MAYA-DEN-260144` |  |
| **Phone** | 904-555-0164 | |
| **Email** | maya.torres@example.org | |
| **Address** | 7824 Cypress Hammock Drive, Jacksonville, FL 32256 | |
| **Language** | English | |
| **Race, ethnicity** | Asked, declined to answer | |

#### PCP evaluation, February 3

| Finding | Value |
|---|---|
| Loud snoring | Yes |
| Witnessed apnea | Yes |
| BMI | 36 kg/m2 |
| STOP-Bang score | 5 (snoring, daytime sleepiness, witnessed apnea, hypertension, BMI over 35) |

Neck circumference is below the STOP-Bang threshold. No measurement is recorded.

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
| Benefit | Medical DME |
| Prior authorization | Required |
| Documentation | Sleep study; REI, AHI or RDI; diagnosis `G47.33`; physician's order; PAP intolerance or preference; dental assessment; identity of the providers; treatment plan |
| Referral and network | Referral chain from primary care, and a dental sleep provider in the network |

### 3. Organization Resource Data

| Organization | Role | NPI (test number) | Address |
|---|---|---|---|
| Riverbend Family Health — Mandarin | Primary care | 2900000144 | 10601 San Jose Blvd, Suite 1401, Jacksonville, FL 32257 |
| River City Sleep Medicine | Refers and orders | 2900000136 | 4500 San Pablo Rd S, Jacksonville, FL 32224-1865 |
| First Coast Dental Sleep Center | Assesses, treats and bills | 2900000128 | 12276 San Jose Blvd, Suite 720, Jacksonville, FL 32223-8674 |
| SunCoast Oral Appliance Lab | Makes the appliance | none | Jacksonville, FL. No street address |
| Florida Blue HMO | Payer | none: payers have no NPI | Jacksonville, FL |

### 4. Practitioner Resource Data

| Practitioner | Role in the story | NPI (test number) | Specialty code (NUCC) |
|---|---|---|---|
| Dr. Elena Ruiz, MD | Primary care physician | 2100000167 | `207Q00000X` |
| Dr. Priya Nanduri, MD | Sleep medicine physician | 2100000159 | `207RS0012X` |
| Dr. Daniel Mercer, DMD | Dental sleep provider | 2100000142 | `1223G0001X` |

### 5. Workflow & Service Data

#### The referral

| FHIR Element | Value |
|---|---|
| **Shared number** (`urn:ohia:referral-id`) | `REF-2026-UC05-001` |
| **Service requested** | Dental candidacy evaluation and treatment for custom oral appliance therapy |
| **From / to** | Dr. Nanduri / Dr. Mercer |
| **Date** | 2026-03-13 |
| **Reason** | OSA (`G47.33`) |
| **Supporting information** | HSAT report, REI, oxygen nadir, Epworth, STOP-Bang score, PAP adherence report, PAP intolerance, appliance order |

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
| **Protrusive setting by visit** | 4.0 mm, 5.5 mm, 6.5 mm |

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
| `I10` | ICD-10-CM | Hypertension | Medical history |
| `E66.9` | ICD-10-CM | Obesity | Medical history |
| `72863001` | SNOMED CT | Snoring | PCP |
| `95806` | CPT | HSAT | Physician |
| `E0601` | HCPCS | APAP device (three-week trial) | Physician |
| `E0486` | HCPCS | Custom oral appliance | Order, authorization, claim |
| `D0150` | CDT | Comprehensive oral evaluation (see [open items](#8-open-items)) | Dentist |
| `D0330` | CDT | Panoramic radiograph | Dentist |
| `D9947` | CDT | Appliance placement | Dentist |
| `D9948` | CDT | Appliance titration | Dentist |

On the dental practice's claims, `G47.33` comes from the referral.

### 7. Timeline & Dates

Times are Eastern.

| Date | Time | Event | Interaction |
|---|---|---|---|
| 2026-02-03 | — | STOP-Bang 5; PCP referral to sleep medicine | background |
| 2026-02-12 | — | Epworth 15; HSAT ordered | background |
| 2026-02-14 | 22:15 | HSAT, through 06:10 | background |
| 2026-02-18 | 08:30 | HSAT result: moderate OSA. APAP ordered | background |
| 2026-02-20 to 03-12 | — | APAP trial, 21 nights | background |
| 2026-03-13 | 09:00 | Sleep follow-up; appliance ordered | 1 |
| 2026-03-13 | 09:30 | Referral sent | 1 |
| 2026-03-16 | 10:00 | Referral accepted (assumed date) | 2 |
| 2026-03-18 | 14:00 | Dental assessment | 2 |
| 2026-03-18 | 15:05 | Readiness report issued | 2 |
| 2026-03-19 | 10:20 | Prior authorization request | 2 |
| 2026-03-20 | 09:12 | Prior authorization approved | 2 |
| 2026-03-23 | 08:30 | Lab order | 3 |
| 2026-04-01 | 15:45 | Appliance completed | 3 |
| 2026-04-06 | 13:30 | Appliance delivered | 3 |
| 2026-04-07 | 08:55 | Claims-sharing package; medical claim at 09:00 | 3 |
| 2026-04-20, 05-04, 05-18 | 10:00 | Titration visits | 3 |
| 2026-04-21 | 07:30 | Claim paid (payment dated 04-22) | 3 |
| 2026-05-18 | 11:02 | Treatment update sent; `Task` completed | 4 |
| 2026-05-19 | — | Repeat HSAT ordered | 4 |
| 2026-05-23 | 22:10 | Repeat HSAT, through 06:05 | 4 |
| 2026-05-25 | 08:20 | HSAT result: REI 7.8 events/hour | 4 |
| 2026-05-25 | 09:11 | Referral closed | 4 |

### 8. Open Items

| # | Item | What it means for a tester |
|---|---|---|
| 1 | Whether the sleep practice would send the referral as IHE 360X is not decided | Test with FHIR |
| 2 | Appointment not built | No scheduling step |
| 3 | No sample CRD card | Build one from the payer rule |
| 4 | Zero amounts in the prior authorization are placeholders | Do not test on them |
| 5 | The exam's code, `D0150`, has not been reviewed by a dentist. `D0160`, a detailed exam for a specific problem, is the alternative. It builds on an earlier comprehensive exam, and this story has none | The code can change |

---

*This dataset is a test vehicle for the Oral Health Data Exchange (ODE) Implementation Guide. It is for Connectathon and interoperability testing only.*
