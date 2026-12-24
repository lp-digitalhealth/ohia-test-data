# Test NPIs

`registry.json` is the one list of NPIs for this dataset: 25 people and 23 organizations. Each entry has its NPI, name, role, NUCC taxonomy code, address, use cases, parent organization, and the FHIR resources that carry the number.

| Number | Meaning |
|---|---|
| `21` + 7-digit sequence + check digit | A person (Type 1) |
| `29` + 7-digit sequence + check digit | An organization (Type 2) |

This is our convention, not a CMS rule. The last digit is a Luhn check digit, calculated with `80840` in front. Issued NPIs are believed to start with 1. On 2026-12-24 none of these numbers was in the public NPI Registry.

## Commands

Node only, nothing to install. Run them in `2026-CMS-Connectathon/`.

| Command | What it does |
|---|---|
| `node npi/generate.js individual` or `organization` | Prints the next unused NPI |
| `node npi/validate.js` | Checks every NPI in the repository; fails on a bad number, one that is not in the registry, the wrong type, or the wrong provider (it compares names). It also fails on a FHIR provider without an NPI that is not listed under `withoutNpi`, and on a taxonomy code that differs from the registry's |
| `node --test npi/npi.test.js` | The unit tests |
| `node npi/check-registry.js` | By hand only: asks the public NPI Registry about each number. "No match" is the wanted answer |

The validator reads JSON, HL7 v2, C-CDA, X12, documents, scripts and the 360X packages. The build runs it with the unit tests on every pull request (`.github/workflows/npi.yml`).

It cannot see everything: it does not read images or PDF files, it does not know whether a taxonomy code exists, and in running text it checks the number but not whose it is.

## Good to know

- **Real organization names.** Entries marked `realOrganizationName` use the name of a real organization with a test NPI that is not its own.
- **A subpart:** `cornell-scott-dental` is part of `cornell-scott`, with its own NPI.
- **A shared NPI:** Austin Oral Surgery uses one for all its locations, because it bills as one practice.
- **An incorporated solo dentist:** `mary-parker-general` and the practice `south-congress-dental` each have one.
- **No NPI** (`withoutNpi` in the registry): payers, CVS Pharmacy, SunCoast Oral Appliance Lab, and the unnamed dietitian and dental hygienist of UC03.
- **Taxonomy codes** were checked against NUCC version 25.0. `verified: false` means that no fitting code was found.
- **Not covered:** `2026-usrealm-testdata/`, a separate dataset that still holds older numbers, some of them real.
