# UC08A FHIR test data — oral evaluation before kidney transplant (Angela Brooks, Humana Medicare Advantage)

**Status: DRAFT. Interaction 2 only: the initial referral (2027-02-02, 11:00).** I1 and I3 to I7 are not built.

Narrative: [`UC08A-Kidney-Transplant-Dental-Clearance.md`](../../../use-cases/UC08-Kidney-dialysis-clearance/UC08A-Kidney-Transplant-Dental-Clearance.md). The same referral as 360X messages: [`360x/`](../../../360x/README.md). Interaction write-up: [`uc08-i2-dental-clearance-referral.md`](../../../use-cases/UC08-Kidney-dialysis-clearance/Interactions/uc08-i2-dental-clearance-referral.md).

## What is here

| Tier | Location | Files |
|---|---|---:|
| Durable (new) | `../../durable/` | 13: five organizations, two practitioners, two locations, three endpoints, one `InsurancePlan` |
| Base | `base/` | 13: `Patient`, two `Coverage`, two `PractitionerRole`, five `Condition`, one `AllergyIntolerance`, two `Subscription` |
| Interaction 2 | `interactions/interaction-02/` | 5 resources + `interaction-02-bundle.json` |

File names and record ids still contain "clearance". They are kept because other systems load the data by them; the text does not use the word.

Folder naming: the request named the use-case folder `uc08-kidney`, with `base/` and `interactions/` inside it. Interaction folders follow the narrative's numbering (I2 is `interaction-02`), not a count of what is built.

## I2 content

| Resource | File | Notes |
|---|---|---|
| `Encounter` | `encounter-nephrology-visit` | Narrative encounter 1, 2027-02-02 09:00, at the Kidney and Hypertension Center. No end time (the narrative gives none). |
| `DocumentReference` | `documentreference-referral-note` | LOINC `57133-1` Referral note, plain text, inline base64. Carries diagnoses, medications, allergies, fistula and bleeding precautions, coverage. |
| `ServiceRequest` | `servicerequest-dental-clearance-referral` | `ode-medical-to-dental-referral`. `REF-2027-008`, active / order / urgent, authored 11:00, requester Dr. Voss, performer Northside (organization). |
| `Task` | `task-dental-clearance-referral` | `ode-referral-task`. `requested`, `referral-sent`, **no `owner`** (set at acceptance, 11:30). |
| `Provenance` | `provenance-dental-clearance-referral` | Author Dr. Voss, transmitter the practice. |
| `Bundle` | `interaction-02-bundle.json` | `transaction`, 30 `PUT` entries (see below). |

**Bundle semantics.** Cumulative and self-loading: it contains the durable and base resources it references plus the I2 resources, all as conditional-free `PUT` by logical id, so reloading is idempotent. It does not include the CDS Hooks, DTR or PAS services of I1/I7, or `org-uc-health` (not referenced by I2). `fullUrl` values are deterministic UUIDs (`uuid5` over the resource type and id); the older bundles use `urn:uuid:Type-id`, which the HL7 validator reports as an error.

## Modeling decisions

- **Requested service is text only.** The narrative's "Profile Gap Found": `ode-medical-to-dental-referral` expects a CPT or HCPCS code and none describes an oral evaluation before transplant. `ServiceRequest.code.text` = "Pre-transplant oral evaluation and treatment"; no code is fabricated. The `ServiceRequest.note` says so.
- **Reason codes** `Z01.818`, `N18.6`, `Z99.2` are ICD-10-CM on a *medical*-authored referral, which the repository rule on diagnosis coding permits. `N18.6` and `Z99.2` are also linked by `reasonReference`. Dr. Okafor's later dental findings must be `code.text` only (I6 work, not here).
- **Performer is the organization**, as in the narrative (Section 5), not a named dentist. `PractitionerRole/role-samuel-okafor-dental` is in `base/` for the later interactions.
- **Single coordination Task** (repository `CLAUDE.md` section 7). I2's acceptance step must update this same id.
- **Medications are in the referral note, as text** (product owner, 2026-12-23), without doses, because the narrative gives none. There are no medication resources in I2. The bleeding sentence needs clinical review.
- **Dialysis schedule and labs are deliberately not in the referral.** The narrative has Dr. Okafor *request* them in I5.
- **Subscriptions** (`base/subscriptions/`): one for Dr. Voss's office, one for Angela's app, both on the `ode-referral-status` topic, filtered `Task?patient=Patient/patient-angela-brooks`. Channel endpoints are synthetic placeholders. They are in `base/` because they span I2 through I6. The R4 `Subscription` has no `note` element, so reasoning lives here.
- **Two `Coverage` resources** (medical, supplemental dental) share member ID `H12345678`, as the narrative does. Both are on the `ServiceRequest` so Northside can see the dental benefit before the later billing.

## ASSUMPTIONS (values not in the narrative)

- Timezone `-05:00` (Cincinnati, February 2027).
- The `Encounter` has no end time or discharge details; encounter 1's participant is Dr. Voss only.
- `Z99.2` onset `2025-12` is derived from "14 months" before 2027-02-02.
- Fistula precaution (left forearm, no BP cuff or IV) is in the referral note. The narrative lists it under the patient, not under the referral; delete the sentence if the referral should carry only diagnoses and allergies.
- No `Consent` is modeled; the narrative has none.
- Organization/practice telecom numbers and e-mail addresses, the `.example.org` endpoint addresses, and the `UC08-HUMANA-MA-2027-*` plan class values are synthetic.
- The Humana organization has no address; none is given in the narrative.
- `Coverage.type` uses v3-ActCode `MCPOL` (medical) and `EHCPOL` (dental) as the nearest codes; `insplan-humana-medicare-advantage-2027` benefit text restates the narrative and is **not** verified against a Humana policy (narrative open items).
- Narrative ⚠️ items carried through unverified: Kidney and Hypertension Center legal name and NPI (none given), Humana plan, contract ID and dental plan code.

## Validation (run 2026-12-17, HL7 validator CLI, FHIR 4.0.1, US Core 6.1.0, terminology server off)

- All 31 individual files and the bundle parse; every local reference resolves; no duplicate ids in the bundle.
- **One error:** `pract-helen-voss` NPI `1000000048` fails the US Core NPI check-digit constraint (`us-core-17`). It is the narrative's placeholder value and is kept as written. `1000000046` is the nearest value that passes. (`pract-samuel-okafor` and the two real organization NPIs pass.)
- Warnings only: narrative (`dom-6`), terminology the offline validator cannot check (NUCC taxonomy, BCP-47, USPS state), and the `ode-*` profile canonicals, which do not resolve yet, so **ODE profile conformance has not been checked**.
- Not run: ODE profile validation (profiles not published at the canonical), loading into `ohia-fhir-test-server`.

## Not built

- I2's 11:30 acceptance (`Task` → `accepted`, `owner` set) and the subscription notification payload.
- I1 coverage requirements (CRD / DTR rule set), I3 to I7, UC08B.
- The `ODEBillingRail` and `ODEInextricableLinkage` extensions: this referral is the dental-for-medical, dialysis/ESRD inextricable-linkage case, but the extensions are still planned in `ode-ig` and have no canonical URL yet, so none is on the `ServiceRequest`.
- Companion guide, readiness checklist, stakeholder matrix and the library master index in the CMS `README.md` do not mention UC08 yet.
