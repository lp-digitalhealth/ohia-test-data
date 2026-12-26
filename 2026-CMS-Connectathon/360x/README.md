# 360X messages

IHE 360X is how many medical record systems send referrals today: an HL7 v2 message and a clinical document (C-CDA), packed in a ZIP file and sent by secure email. This folder holds realistic examples for testing a system, or a bridge to FHIR, that has to read and answer them.

**All people are synthetic. Not yet reviewed by a clinician** (see "To review").

## The kidney referral (UC08A)

Dr. Voss, a kidney specialist, refers Angela Brooks to a dentist before a kidney transplant. Story: [UC08A](../use-cases/UC08-kidney-oral-evaluation/UC08A-Kidney-Transplant-Oral-Evaluation.md). Every v2 message in readable form: [`uc08-kidney/MESSAGES.md`](uc08-kidney/MESSAGES.md).

| Folder in `uc08-kidney/` | What it is | v2 message | Clinical document |
|---|---|---|---|
| `01-request-coded` | The referral, with coded problems, medications and allergies | `OMG^O19` | Referral Note |
| `02-request-semi-structured` | The same facts, as text under headings | `OMG^O19` | Progress Note |
| `03a-request-text-in-ccda` | The same facts, as one block of text. **Not standard 360X** | `OMG^O19` | Unstructured Document, text |
| `03b-request-pdf-in-ccda` | The same facts, as a PDF. **Not standard 360X** | `OMG^O19` | Unstructured Document, PDF |
| `03c-request-plain-letter` | The same facts, as a plain letter with no package. **Not standard 360X** | `OMG^O19` | none; `letter.txt` |
| `04-accept` | The dentist accepts | `OSU^O51` | |
| `05-appointment-booked` | The first visit is booked | `SIU^S12` | |
| `06-interim-result` | Findings, plan and questions for Dr. Voss | `OSU^O51` | Consultation Note |
| `07-outcome` | Treatment complete, no active oral infection | `OSU^O51` | Consultation Note |
| `08a` to `08g` | Declined; declined after accepting; appointment moved; appointment cancelled; no-show; cancellation asked for; cancellation confirmed | `OSU^O51`, `SIU^S13`, `S15`, `S26` | |

Each folder holds `message.hl7`, `document.xml` where there is one, and `package.zip`, which is what is really sent and holds the same files plus an index.

**Why two kinds of request.** A sender's note may be coded or only text under headings. C-CDA's Referral Note must have coded problems, medications and allergies, so a text note cannot be one. 360X also accepts a Progress Note, which may be text only.

**The dentist's findings are text**, because dentists do not code diagnoses. There are no CDT codes.

Not built: appointment messages for the later visits, and the secure email around the package.

## The kidney practice's own records

`uc08-kidney-records/` holds what Dr. Voss's system keeps in its database before any message exists. Plain records: no FHIR, no 360X. One JSON file per table, each a list of rows; a column that ends in `_id` names a row in another file.

| File | Holds |
|---|---|
| `practice`, `clinician` | Both practices, Dr. Voss and Dr. Okafor |
| `patient`, `coverage` | Angela Brooks and her two plans |
| `problem`, `medication`, `allergy` | Her chart, in the order the note lists them (`position`) |
| `visit`, `document` | The visit of 2027-02-02 and its note |
| `referral_order` | The referral |

Use them to test a system that must *build* message 01 from its own data.

**Columns for US Core.** Most are empty (`null`), because Angela's story does not say. An empty column adds nothing to a message.

| File | Column | Filled with |
|---|---|---|
| `practice` | `npi` | The practice's own test NPI |
| `clinician` | `phone` | The clinician's own number, if not the practice's |
| `patient` | `race_code`, `ethnicity_code` | A category of US Core, by its CDC code, or `ASKU` (asked, and not answered) or `UNK` |
| | `race`, `ethnicity` | The words for it |
| | `birth_sex` | `F`, `M` or `UNK` |
| `coverage` | `group_number`, `plan_number` | As on the insurance card |
| | `relationship` | Who the patient is to the insured person: `self`, `spouse` or `child` |
| | `insured_given_name`, `insured_family_name`, `insured_birth_date` | The insured person, if that is not the patient |
| `problem` | `status`, `ended` | `active`, `inactive` or `resolved`; the last day |
| `medication` | `status` | `active`, `on-hold`, `stopped` or `completed` |
| | `dose`, `dose_unit`, `directions` | The amount for one time, its UCUM unit, and the words on the label |
| | `started`, `ended` | The first and the last day |
| | `prescriber_id`, `prescribed_on` | Only if the practice knows who prescribed it. Who wrote the list is not enough |
| `allergy` | `code`, `code_system`, `code_name` | The substance, in `RxNorm` or `SNOMED CT` |
| | `reaction`, `reaction_snomed`, `reaction_snomed_name` | What happened |
| | `status` | `active`, `inactive` or `resolved` |

## Check the messages

Everything is written from one list of facts, `tools/facts.py`: the messages by `tools/build.py`, the records by `tools/records.py`. Change the facts, not the files.

```bash
pip install lxml==6.2.1
```

```bash
tools/get_rules.sh /tmp/ccda-rules
```

```bash
python3 tools/build.py && python3 tools/records.py && python3 tools/check.py --rules /tmp/ccda-rules && python3 tools/test_check.py --rules /tmp/ccda-rules
```

`check.py` looks at the 360X fields, HL7's C-CDA R2.1 rules and schema, HL7's code lists, the package index, and whether each version of the request, and the practice's records, say the same things. `test_check.py` makes deliberate mistakes and expects each to be caught. GitHub runs all of it on every change here.

What the checks do not show: that a real product accepts these messages. No outside 360X tool or partner system has been tried. The code lists are those shipped with HL7's rules, not the latest release.

## Assumptions

| Item | What was assumed |
|---|---|
| Date to be seen by | 2027-02-16, two weeks after the referral. For the nephrologist to confirm. 360X puts it in the order (`TQ1-8`); the letters repeat it, the coded and text notes do not |
| Medication strength and dose | Not stated, because the story gives none. The codes name the drug and form only, for example "clopidogrel Oral Product" |
| Diagnosis `I12.0` | Sent with its ICD-10-CM code only. No exact SNOMED CT code was found |
| Organization and patient number authorities | Numbers under `2.999`, the range reserved for examples |
| Variants `08a` to `08g` | Reasons and times are invented |

## To review

- **A nephrologist:** the medication list, and this sentence in the referral: "She takes clopidogrel and low-dose aspirin. Please contact our office about bleeding risk before any extraction."
- **A dentist:** the findings, plan, questions and final report.

## Sources

| Source | Used for |
|---|---|
| [IHE 360X, Rev. 1.2](https://www.ihe.net/uploadedFiles/Documents/PCC/IHE_PCC_Suppl_360X.pdf) | Messages, required fields, codes, package metadata |
| [IHE XDM, ITI-32](https://profiles.ihe.net/ITI/TF/Volume2/ITI-32.html) | The layout of the ZIP file |
| [360X implementation guide](https://oncprojectracking.healthit.gov/wiki/display/TechLab360X/360X+Implementation+Guide) and its sample package | Package metadata examples |
| [HL7 C-CDA R2.1 rules](https://github.com/HL7/CDA-ccda-2.1) and [CDA schema](https://github.com/HL7/CDA-core-2.0) | Checking the documents. Downloaded when needed, not copied here |
| [HL7 C-CDA examples](https://github.com/HL7/c-cda-examples) | How to write problems, "no known allergies" and medications |
| [RxNav, US National Library of Medicine](https://lhncbc.nlm.nih.gov/RxNav/) | Medication codes |
| UC08A narrative and FHIR fixtures in this repository | Every clinical fact |
