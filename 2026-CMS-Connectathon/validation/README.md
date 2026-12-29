# FHIR validation

HL7's validator checks every FHIR file in [`../fhir-resources/`](../fhir-resources/) on every pull request that changes one, and on `main`. The workflow is [`fhir-validator.yml`](../../.github/workflows/fhir-validator.yml), one job for each use case.

**The build fails on**

- an error that is not in [`accepted.json`](accepted.json)
- an accepted error that is gone: take it off the list
- a file without a result, or a JSON file that is neither FHIR nor named in `NOT_FHIR` in `validate.py`
- a profile that a file names and the validator cannot find, or a code system without a code list that is not named in `NO_CODE_LIST`
- a run in which the terminology server failed

Warnings do not fail it.

## Versions

| What | Version | Set in |
|---|---|---|
| HL7 FHIR validator | 7.0.10, checked by its SHA-256 | workflow |
| FHIR | R4 (4.0.1) | `validate.py` |
| ODE guide (`ode-ig`) | one commit, built with SUSHI 3.21.1 | workflow |
| US Core | 6.1.0. PAS, PDex and CARIN bring in 7.0.0 as well, so the check runs on copies that name 6.1.0. The files themselves name no version. The payer guides' own references still go to 7.0.0 | `validate.py` |
| Clinical Order Workflows | 1.0.0-ballot | `validate.py` |
| Da Vinci CDex, PAS, PDex | 2.0.0, 2.2.1, 2.2.0 | `validate.py` |
| CARIN Blue Button | 2.2.0 | `validate.py` |
| ARex | 0.2.0, a copy in [`arex/`](arex/), because it is in no package registry | `validate.py` |

Codes are checked by HL7's public terminology server, `tx.fhir.org`. It is not ours and its code lists change, so an error can appear without a change here. If it is away or fails during a run, the check tries three times and then fails.

**Not checked:** CDT and X12 codes, which the terminology server does not have; the codes in our own two code systems; whether a drug is in US Core's medication value set, which asks for an RxNorm version the server does not hold (the RxNorm code itself is checked); and whether the content is clinically right.

## The accepted list

Each group in `accepted.json` has a `kind`, a `reason` and its errors by file, place, message and count.

| Kind | Meaning |
|---|---|
| `open` | Not decided yet. It does not fail the build |
| `accepted` | The owner has accepted it |
| `planned ODE extension` | It comes only from an oral extension. Not a defect |

Only the owner turns `open` into `accepted`. A new `open` entry needs the owner's review.

## Run it

Needs Python 3 and Java 17, and `validator_cli.jar` and `ode-ig` as in the workflow.

```bash
python3 validate.py --jar validator_cli.jar --guide ode-ig/fsh-generated/resources --folder purpose-built/uc08-kidney
```

| File | What it does |
|---|---|
| `test_validate.py` | Tests the check itself, without the validator |
| `test_dental_claims.py` | Fails if a dental claim, form or payer rule has an ICD code; if a dental diagnosis has one; if a medical diagnosis, whoever recorded it, has lost its code; or if the CDT code of an exam or radiograph in UC01, UC02, UC04a or UC05 is lost |
| `test_uc01.py` | Fails if UC01's data or documents go back to the old story, if a step has the wrong status or date, if the report does not answer the open questionnaire item, or if a Bundle differs from the files |
| `test_uc03.py` | Fails if UC03's referral, acceptance, visit, prior authorization, reports and claim are out of order, if a document has a broken link, or a number or date that is not in the data, if the scaling is shown as done or billed, if chlorhexidine comes back, if a treated area differs between records, or if a Bundle differs from the files |
| `test_prior_auth.py` | Fails if a prior authorization request lacks a part that the Da Vinci profile requires, or if an error on the list about that profile is about anything but a CDT code |
| `test_referral_dates.py` | Fails if a referral in UC01, UC04a or UC08, or its Task, states a priority again, or loses the date to be seen by |
| `test_uc04a_images.py` | Fails if UC04a's photos differ from their ARex entries or are stand-ins again, if its radiograph after treatment differs from its ARex entry or from the sample image, if the referral Task does not list it, or if a Bundle differs from the files |
| `test_uc07.py` | Fails if a UC07 DICOM file does not match its `ImagingStudy`, if a Bundle differs from the files, if Linda's subscription does not follow the referral, if the payer's member number loses its version, or if cold sensitivity comes back |
| `test_uc07_documents.py` | Fails if a UC07 document has a broken link, names a date, code, amount, identifier or file that is not in the FHIR data, or if Linda's messages differ between documents |
| `test_uc08.py` | Fails if the word "clearance" comes back in a UC08 name, id or text, or if a link in its documents is broken |
| `test_reported_medicines.py` | Fails if a medicine the patient shared from an app is missing from the referral, or is recorded as an order (UC01, UC03) |
| `broken_on_purpose.py` | Breaks good files and expects the validator to notice each |
