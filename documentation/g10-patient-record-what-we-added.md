# Patient records for the read-only patient-data API: what we added, in plain English

**Who this is for:** anyone who wants to know why Joe Castle and Sarah Okonkwo have a lot more in their charts than the dental stories need.

**Where the data lives:** `2026-CMS-Connectathon/fhir-resources/purpose-built/g10-patient-api/`

## Why we did this

The dental use cases only needed a dentist's view of each patient: teeth, x-rays, referrals, claims. A patient-facing app that reads a chart through the standard US Core interface expects much more: allergies, medicines, vaccines, vital signs, lab results, and who the patient is (sex at birth, race, ethnicity). Without those, a consumer building against our test server would get empty answers for most of the standard searches and could not tell "our data is thin" from "my app is broken."

So we picked two patients we already had and gave each a complete, believable medical chart. Everything the dental stories said stays the same. We only added the missing medical side.

## The two patients

| | Joe Castle | Sarah Okonkwo |
|---|---|---|
| Age / story | 16, has asthma, root canal referral (UC07) | 35, no dental home, root canal after a virtual visit (UC04a) |
| Medical office (invented) | Bluebonnet Hollow Pediatrics, Dr. Imogen Pell | Mesquite Trail Family Medicine, Dr. Tobias Wren |
| Medical visit | Well-child visit with asthma follow-up, 2026-05-12 | Annual physical, 2026-04-21 |
| Visit date relative to dental story | About two months before the 2026-07-08 dental evaluation | About three months before the 2026-07-14 virtual visit |

## What we added for each patient

| Area | Joe | Sarah |
|---|---|---|
| **Who they are** | Sex at birth: male. Race: White. Ethnicity: not Hispanic or Latino (see "Things to confirm") | Sex at birth: female. Race and ethnicity recorded as **unknown** (a real, allowed answer, not a blank) |
| **Medical practice** | The practice, its doctor, the doctor's role, and the office location | Same |
| **Visit** | One office visit tied to the asthma problem already in his chart | One office visit |
| **Allergies** | "No known allergy" | **Penicillin allergy, confirmed**: rash, moderate |
| **Medicines** | Three asthma medicines written as prescriptions (a daily inhaler, a daily tablet, a rescue inhaler), based on what his mother already reported at the dental visit. The rescue inhaler was also dispensed by a CVS pharmacy | Over-the-counter ibuprofen as a patient-reported medicine, based on what she already reported at the virtual visit |
| **Vaccines** | Tdap, meningococcal, two HPV doses, 2025–26 flu shot | Tdap, 2025–26 flu shot, 2025–26 COVID-19 shot |
| **Vital signs** | Height, weight, BMI, BMI percentile for his age, blood pressure, heart rate, breathing rate, temperature, oxygen level | Same, without the age percentile (that only applies to children and teens) |
| **Smoking status** | Never smoked (new) | Never smoked (already existed) |
| **Lab work** | One blood draw and a complete blood count (white cells, hemoglobin, hematocrit, platelets) | Same |
| **Record of who wrote it** | One note saying the medical practice authored the new items | Same |

## What we deliberately left out

- **Goals and care teams.** Both patients are healthy. We did not invent a "dental health goal" because there is no such standard thing.
- **Devices.** Neither patient has an implant or similar device.
- **Pregnancy status.** Not relevant to either story.
- **A dispense record for Sarah.** Her only medicine is over the counter.

An empty result for any of these is the correct answer. Consumers should handle it.

## What we changed in the copied dental records

The dental data was copied into the new folder so each chart is complete in one place. While copying we:

1. **Gave every file a patient prefix** on its id (`joe-…`, `sarah-…`). The two dental stories reused a few ids, which would have collided on one server.
2. **Removed pieces that belong to the exchange scenarios**, not to a chart: the image-sharing manifests, imaging study pointers, claims and eligibility, consent, and appointment records. References to them were cut from the copied files.
3. **Declared the right US Core profile** on resources that were missing one (clinical notes, radiology reports, care plans, coverage, the practice organizations, clinicians and locations).
4. **Added the few details those profiles insist on**: a radiology category and a standard LOINC code next to the existing dental code, a standard note type and category on clinical notes, and a plain-text summary and "plan" category on care plans. No existing dental code was changed. One dental code was added later, on 2026-12-27: Sarah's exam of 2026-07-15 (`D0140`), to match UC04a.

## Real versus invented

- **Invented:** both patients, both medical practices, both doctors, all identifiers, phone numbers and NPIs.
- **Real:** the street addresses of the two practices and of the CVS pharmacy (all in Austin, 78704), used so the data looks like a real Austin chart. Map coordinates are approximate. No real business or person is meant.
- Practice and doctor names were invented and **not searched against business registries**. If one turns out to match a real business, rename it.

## Things to confirm

- **Joe's ethnicity.** The instruction was "Joe: white." We read that as race and chose "not Hispanic or Latino" for ethnicity. Change it if that was not the intent.
- **Penicillin allergy date.** The older plan mentioned an authoring date of 2026-11-12. We dated it at the annual physical (2026-04-21) so it exists before the dental visit. Say so if the later date matters.
- **Ingredient-level medicine codes.** Joe's three prescriptions use the same ingredient-level codes his dental record already had, because no strength was ever recorded. The dispensed rescue inhaler uses a specific product code. We did not make up strengths.

## Repairs made to the copied dental records after validation

Running the HL7 validator against US Core 6.1.0 turned up problems in the original files. In the **copies only** (the originals are untouched) we:

- Fixed wrong display names on codes (the code stayed the same): the NUCC provider specialty names, an ICD-10 caries name, plus our own vaccine and inhaler names.
- Gave the two dental `PractitionerRole`s an invented 555 phone number, because US Core requires contact details or an endpoint and the endpoints were removed with the exchange pieces.
- Replaced `example.org` web addresses used as identifier systems with `urn:ohia:` names, because the validator rejects example URLs there.
- Corrected the last digit of three NPIs that failed the standard check-digit test (`us-core-17`). They are still synthetic.
- **Removed ICD-10 diagnosis codes from the dentists' own findings** (caries, pulpitis, periapical abscess). Dentists do not code dental diagnoses. The findings are now plain text. Joe's asthma, recorded by the pediatric practice, keeps its ICD-10 code. (Sarah's original code, K04.01, also meant "reversible" pulpitis, the opposite of her story.)
- **Reversed a link HAPI refuses.** Sarah's periapical-findings `Observation` pointed at its `DiagnosticReport` with `derivedFrom`, which FHIR does not allow (HAPI rejects the whole load). In the copy the report now lists the finding in `result`, which is the allowed direction.
- Removed a wrong SNOMED/RoleCode coding from Sarah's dental office `Location` ("outpatient pharmacy" was the code) and from her in-office `Encounter` ("Care regime" was what the code meant); the descriptive text stays.

## Known problems in the original dental data that we did NOT change

These need a decision from the data owner (also filed as an issue). The original UC04a, UC07 and other files still carry ICD-10 codes on dental findings; see the issue:

- **The ODE profile and tooth extension** referenced by the referral cannot be found by the validator unless the ODE IG is loaded alongside US Core. Not a data error.

## How it was checked

- **Structural checks (scripted, run on the final files):** every file parses; the file name, folder and resource type match; every reference resolves inside its own patient's bundle; ids are unique; the two patients share no ids; every bundle entry is a `PUT` to its own id; the file count equals the bundle entry count; every resource declares a profile; the NPIs we invented pass the check-digit test.
- **Codes we added** were looked up on the public terminology server (tx.fhir.org) and RxNav.
- **HL7 validator, US Core 6.1.0, run on both bundles:** Joe 0 errors; Sarah 2 errors before the `derivedFrom` repair, both from original data (the `derivedFrom` target and the ODE tooth extension that the validator cannot find); the validator was not rerun after the repair. Both Bundles were also loaded into an empty HAPI FHIR server (latest image, R4): 67 and 51 resources created (Sarah's bundle has held 52 since 2026-12-27), with searches by patient returning the expected counts. The warnings are mostly "resources should have narrative", unresolved ODE and CDT definitions, and a few terminology-binding notes (for example the blood specimen code is not in US Core's specimen-type list). Not all warnings were reviewed one by one.
- **Not checked:** loading into a running server, and the search behaviour of any server over this data.
