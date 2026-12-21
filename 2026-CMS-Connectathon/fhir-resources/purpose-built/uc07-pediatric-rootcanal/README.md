# UC07 FHIR test data — DentaQuest Texas: root canal, build-up and crown (Joe Castle)

**Status: DRAFT. Interactions 1, 2 and 4 (I1, I2, I4) for the November connectathon, and Interaction 6 (I6, patient access) for a later event with patient-facing apps.** I3 and I5 were added 2026-11-30 (owner-approved); I4 carries a minimal pull-in from I3. This file describes what is actually committed here. It replaces nothing: `../../../use-cases/UC07-Texas-Medicaid-Pediatric-RootCanal/README-fhir.md` describes a 71-file set that is **not** this folder and is not on any branch of this repository.

Narrative: [`UC07-Texas-Medicaid-Pediatric-RootCanal.md`](../../../use-cases/UC07-Texas-Medicaid-Pediatric-RootCanal/UC07-Texas-Medicaid-Pediatric-RootCanal.md). Test-server roles for the event: section 8 of [`UC07-companion-guide.md`](../../../use-cases/UC07-Texas-Medicaid-Pediatric-RootCanal/UC07-companion-guide.md).

## What is here

| Tier | Location | Files |
|---|---|---:|
| Durable (new, UC07) | `../../durable/` | 13: three organizations, two locations, two practitioners, three endpoints, and the DentaQuest D3320 / D2950 / D2740 prior-authorization rule (`PlanDefinition`, `Library`, `Questionnaire`) |
| Durable (edited) | `../../durable/cds-hooks/cds-hooks-discovery-dentaquest.json` | A second `order-sign` service added next to the D7210 one (the only existing file edited; 10 lines appended) |
| Base | `base/` | 5: `Patient`, `RelatedPerson`, `Coverage`, two `PractitionerRole` |
| Interaction 1 | `interactions/interaction-01/` | 26 resources (22, plus asthma and three medications added 2026-11-30) + `interaction-01-bundle.json` + 2 sample radiographs in `arex-payloads/` |
| Interaction 3 | `interactions/interaction-03/` | 4 resources + `interaction-03-bundle.json`. The treatment visit and its three procedures stay in `interaction-04/` |
| Interaction 5 | `interactions/interaction-05/` | 2 claims-sharing `ExplanationOfBenefit` + `interaction-05-bundle.json` |
| Interaction 4 | `interactions/interaction-04/` | 14 resources + `interaction-04-bundle.json` + 1 sample radiograph in `arex-payloads/` |
| Interaction 2 | `interactions/interaction-02/` | 11 resources + `interaction-02-bundle.json` + 3 payload files in `arex-payloads/` (two sample radiographs, one synthetic clinical note) |
| Interaction 6 | `interactions/interaction-06/` | 9 resources (the payer's view: 7 CARIN Blue Button 2.2.0 profiled `Patient`, `Coverage`, `Organization` and `Practitioner` copies with ids ending `-payer`, and 2 financial oral `ExplanationOfBenefit`) + `interaction-06-bundle.json` + `crosswalk.json` + `check_interaction_06.py` |

The new durable files are `org-pediatric-dental-tx`, `org-restorative-dental-tx`, `org-dentaquest-tx`, `loc-pediatric-dental-tx`, `loc-restorative-dental-tx`, `pract-mary-parker`, `pract-max-garcia`, `endpoint-pediatric-fhir`, `endpoint-restorative-fhir`, `endpoint-dentaquest-tx`. They are **new records** and no existing durable file was edited: UC02a already has a `pract-parker` (a different clinician, NPI and practice) and an `org-dentaquest` (different endpoint and identifiers).

## I1 content (what the narrative's first interaction needs)

Evaluation record (`encounter-eval`, two diagnoses for tooth #4, two uncoded findings), two radiographs as `ImagingStudy` pointers with CDT-coded `DiagnosticReport`s, clinical notes and treatment plan, three CDT procedures (D0140, D0220, D0270), the referral `ServiceRequest` (`ode-dental-to-dental-referral`), the provider-to-payer `Communication`, the single referral `Task`, a `Provenance`, and an ARex manifest of the two image entries (see below).

## I2 content (prior authorization for D3320, D2950, D2740)

- **Payer rule (durable, synthetic DentaQuest policy, owner-approved):** `plandef-dentaquest-d3320-d2950-d2740-pa-rule`, `lib-dentaquest-d3320-d2950-d2740-pa-logic` (a **stub**: the CQL header only, like the D7210 library; the rule is stated in its description and applied by the test server's CRD service, not by executing CQL) and `questionnaire-dentaquest-d3320-d2950-d2740-pa-dtr`. Rule: the three services on one tooth are one bundled request, decided as one authorization with one result per line; clinical notes and radiographs are required.
- **DTR:** `questionnaireresponse-dentaquest-pa` (answers all eight Questionnaire items) and `task-dtr`, a documentation-requirement `Task` (requester DentaQuest, owner the restorative practice) closed when the authorization is decided, as the narrative says. It is **not** a second coordination Task for the referral: that remains the single `task-referral`.
- **PAS:** `claim-pa-request` (use `preauthorization`, three service lines on tooth #4, K02.53 principal and K04.7) and `claimresponse-pa-approval` (outcome `complete`, PA `TX-DQ-PA-2026-061204`, 2026-07-15 to 2027-01-11 = 180 days, one `A1` "Certified in total" result per Claim line).
- **ARex:** `arex-manifest-pa-docs` with three entries, `arex-entry-pa-periapical`, `arex-entry-pa-bitewing`, `arex-entry-pa-narrative` (real SHA-256 over the files in `arex-payloads/`), and `arex-provenance-pa-docs` (placeholder signature, as in I1). The entry ids carry `-pa-` because I1's `arex-entry-periapical` and `arex-entry-bitewing` are different resources (the referring practice's server); the companion guide listed the I1 ids and has been corrected.
- **Scheduling:** `appointment-consultation` (2026-07-22 09:30) and `task-referral`, updated under the **same id** (see Bundle semantics).

### How the Claim finds the ARex manifest (local convention, owner decision)

ARex defines no link from a `Claim` to a manifest. Two links are used and a check asserts they agree:

1. `Claim.identifier[1]` (`https://restorativedental.example.org/pa-request-id|PA-REQ-2026-UC07-001`) is the same identifier as the manifest's transaction-context `businessIdentifier`, so a payer finds the manifest through ARex's `transaction-identifier` search parameter.
2. `Claim.supportingInfo[2]` references the manifest `List` directly, under the local category `urn:ohia:claim-supporting-info-category|arex-manifest`.

**Why a local category (a PAS finding):** PAS 2.2.1 `profile-claim` restricts the `AdditionalInformation` slice's `value[x]` to a short list of reference targets that does not include `List`. Slicing is open, so a `supportingInfo` entry with a different category falls outside that slice. The HL7 validator reports it as an information message ("does not match any known slice") and one warning (the code is not in the extensible `PASSupportingInfoType`); **no error**.

### PAS findings to feed back to the PAS authors (known errors left in the data on purpose, owner decision)

| # | Finding | Where | Effect on this data |
|---|---|---|---|
| 1 | `Claim.item.productOrService` has a **required** binding to `X12278RequestedServiceType`, which lists CPT, HCPCS, ICD-10, NDC and X12 codes but **not CDT** (`http://www.ada.org/cdt`). A dental PA cannot be expressed with the dental code set. | `profile-claim-base`, `Claim.item.productOrService` | The Claim uses CDT only. The validator reports **3 errors**, one per service line. The existing UC02a PAS Claims have the same defect (not edited, not validated here). |
| 2 | `AdditionalInformation.value[x]` does not allow a `List`, so there is no profile-conformant way to point a PAS Claim at an ARex manifest in that slice. | `profile-claim`, `Claim.supportingInfo:AdditionalInformation.value[x]` | The local category above. |

### Values in I2 not in the narrative (ASSUMPTIONS)

- PA request identifier `PA-REQ-2026-UC07-001`, claim identifier `PA-CLM-2026-UC07-001`, manifest identifier `MAN-2026-0710-0001`, response identifier `PA-REQ-2026-UC07-001-R1`.
- `QuestionnaireResponse` authored 2026-07-10 08:45 (the narrative gives 08:15 for DTR and 09:00 for submission, nothing between).
- Appointment end 10:00 is the narrative timeline's next event (treatment completed 10:00), not a booked duration.
- The referral `Task` moves directly from `referral-sent` to `appointment-confirmed` and gets its `owner` (Dr. Garcia) at 2026-07-15 15:00: the narrative has no separate "accepted" step.
- X12 codes not in the PAS package and **not verified**: item category `26` (Endodontics) and `25` (Restorative), care-team role `82` (Rendering Provider), report type `OZ`, review action `A1`. The systems and the `HS` / `I` / POS `11` values match the PAS package's own examples.
- The ARex manifest's `requestingOrganization` is DentaQuest (the party that retrieves); in I1 it is the receiving practice.
- The payer-rule canonical URLs use the synthetic base `https://dentaquest.example.org/fhir/`.

## I2 Provider Access content (the payer's view, read before the request is submitted)

Folder: `interactions/interaction-02/provider-access/`. This is **DentaQuest's** record, read by Dr. Garcia's practice on 2026-07-09 through the plan's Provider Access API (Da Vinci PDex 2.2.0). It is kept in its own folder because it is payer-side data: it is **not** part of `interaction-02-bundle.json` and should not be loaded into a practice's server.

| File | What it is |
|---|---|
| `group-restorative-dental-tx-attribution-payer` | `Group`, `pdex-provider-group|2.2.0`: the practice's attribution list at the plan. One member, Joe, attributed to Dr. Garcia from 2026-07-08 (the day the I1 referral notice arrived) |
| `patient-…-payer`, `coverage-…-payer`, three `org-…-payer`, two `pract-…-payer` | The plan's member, coverage, practices and dentists. **Same ids as Interaction 6**, identical except `meta.lastUpdated` (2026-07-09 here, 2026-07-28 there): the same logical resources at an earlier time |
| `eob-recall-visit-2025-07-c4bb-basis`, `eob-recall-visit-2026-01-c4bb-basis` | Two paid history claims on `C4BB-ExplanationOfBenefit-Oral-Basis|2.2.0`, the **non-financial** profile: no item amounts, no totals, no payment amount |
| `provider-access-bundle.json` | A transaction of ten `PUT`s, exactly the files above; `fullUrl`s on `https://dentaquest.example.org/fhir`, as in Interaction 6 |
| `crosswalk.json` | How the practice reaches the member, why Joe is on its list, how payer-side resources match provider-side ones, and what a client should find |
| `check_provider_access.py` | The checks described below |

Durable: `durable/endpoints/endpoint-dentaquest-tx-provider-access`.

### Provider Access values not in the narrative (ASSUMPTIONS, owner-approved 2026-11-30)

- **The two earlier visits are invented.** 2025-07-15: D0120, D1110, D0274, D1206. 2026-01-20: D0120, D1110, D1206. Both at Dr. Parker's practice, which makes Joe her established patient. No provider-side fixture exists for either visit. They were added so the coordinator has a history to read; the dates, claim numbers (`DQ-EOB-2025-UC07-H01`, `DQ-EOB-2026-UC07-H02`) and processing dates are synthetic.
- **D1110, not D1120.** The owner approved "child cleaning (D1120)". Joe was 15 at both visits and has permanent teeth, so the claims carry D1110 (adult prophylaxis). **Owner confirmed D1110 on 2026-11-30.**
- **No diagnosis on the history claims.** The profile does not require one, and none was invented.
- **Attribution starts on 2026-07-08.** The assumption is that DentaQuest attributes a member to a practice when it receives a referral notice naming that practice. No published DentaQuest rule says so. The notice itself is not Provider Access content and is not returned.
- **No prior authorizations and no clinical (USCDI) data are returned.** As of 2026-07-09 the plan holds none for Joe.
- **Read and search, not bulk export.** PDex defines Provider Access as `Group/[id]/$davinci-data-export`. That is deferred; the data is shaped so it can be exported later.

### Provider Access: what was checked, and what was not

`python3 check_provider_access.py --c4bb hl7.fhir.us.carin-bb-2.2.0.tgz --pdex hl7.fhir.us.davinci-pdex-2.2.0.tgz` (packages from packages.fhir.org): 375 checks pass. Four deliberate errors were each caught (an amount added, a line on tooth #4, a requested code in the history, a claim dated after the request). `check_interaction_06.py` still passes (432). **Not run:** the HL7 FHIR Validator, so invariants, terminology (CDT, place of service) and US Core are unchecked; the ATR profiles that `pdex-provider-group` points at for its member, coverage and organizations (the resources declare CARIN Blue Button profiles, and only the required elements of the ATR profiles were compared by hand).

## I4 content (closing the loop, 2026-07-22 13:30 to 13:35)

- **The referral travels unchanged (2026-12-21).** The treating practice sends `servicerequest-referral.json` as it received it, `status: active`, beside the completed `Task`. Only the referring practice completes its own referral, which is why interaction 5 shows it `completed`. See the CMS folder's `CLAUDE.md`, section 7.

- **The push from Dr. Garcia to Dr. Parker:** `clinicalimpression-posttx-summary` (the narrative's summary text, verbatim, with the three procedures, the post-op `ImagingStudy` and the note as `investigation`), `documentref-postop-clinical-note` (text note, inline like I1's), `careplan-posttx` (the narrative's three recommendations as three activities), and `communication-thank-you` (the narrative's text, verbatim).
- **The thank-you is deliberately separate:** a `Communication` with category "provider-to-provider courtesy communication (non-clinical)". It is referenced by no clinical resource and is not a `Task.output`, so a receiving system can tell courtesy from clinical content (the test in the I4 narrative).
- **Post-op radiograph, by ARex:** `imagingstudy-postop` (pointer) + `arex-manifest-postop` + `arex-entry-postop-periapical` (real SHA-256 over `arex-payloads/radiograph-postop.png`, an 8x8 placeholder) + `arex-provenance-postop` (placeholder signature). The requesting organization is the **pediatric** practice (the party that retrieves).
- **Referral closed (13:35):** `servicerequest-referral` (same id as I1, `completed`) and `task-referral` (same id as I1 and I2, `completed`, `businessStatus` `outcome-final`, the ODE sub-status UC04a and UC02b use for a closed referral). `Task.output` lists the fulfillment set; the thank-you is not in it.

### Minimal pull-in from the deferred I3 (owner decision)

The guide lists the treatment `Encounter` and the three `Procedure`s under I3, which is deferred. At the owner's direction I4 includes `encounter-treatment`, `procedure-d3320`, `procedure-d2950` and `procedure-d2740` so the summary has structured links. The consult `Encounter`, the `Consent` and the eligibility record stay with I3 and are **not** in this data set, so "guardian consent obtained" appears in the summary text only. `Procedure.basedOn` can reference only a `CarePlan` or `ServiceRequest`, so each procedure is `basedOn` the referral and traces the PA number (`TX-DQ-PA-2026-061204`) in its note.

### Consequence of reusing the referral id for the post-op manifest (owner decision, option B)

The I4 manifest and its `ImagingStudy` carry the same business identifier as the I1 radiograph manifest (`urn:ohia:referral-id|REF-2026-UC07-001`). An ARex `transaction-identifier` search for the referral id therefore returns **two** manifests (I1 and I4); the I2 manifest uses the PA request id and is not returned. A consumer tells the two apart by `List.title`, `List.date` and `requestingOrganization`. A check asserts exactly this set.

### Values in I4 not in the narrative (ASSUMPTIONS)

- The treatment `Encounter` starts at 10:00 on 2026-07-22 (the narrative's single timestamp for the three procedures); there is no end time, and the procedures carry the date only.
- The post-op radiograph carries the date only (no time given), and is coded D0220 like the I1 radiographs; it is not billed in this data set.
- The post-op manifest expires 14 days after publication (13:30 on 2026-07-22), borrowed from the other manifests; the manifest identifier `MAN-2026-0722-0001` and the URLs are synthetic.
- `outcome-final` is taken from the sibling scenarios; the ODE profile source is not available here to confirm it.
- The I2 `Appointment` stays `booked` (the narrative does not call for an update after the visit).

## Radiographs: ARex manifest plus `ImagingStudy` pointer

Owner decisions for this event: radiographs are **an ARex manifest of image entries plus an `ImagingStudy` pointer**; WADO-RS is deferred.

- `arex-manifest-radiographs` is a `List` (profile `arex-manifest`) listing `arex-entry-periapical` and `arex-entry-bitewing` (`DocumentReference`, profile `arex-content-entry`). Each entry has an absolute `url`, a `size`, and a SHA-256 `arex-digest` computed over the file in `arex-payloads/`. No inline data.
- **Link convention (decided, not an ARex rule):** each `ImagingStudy.identifier` repeats the manifest's transaction-context `businessIdentifier` (`urn:ohia:referral-id|REF-2026-UC07-001`). A consumer finds the manifest with ARex's `transaction-identifier` search parameter. ARex v0.2.0 does not define any `ImagingStudy` link.
- The payload files are **sample radiographs, not Joe Castle's** (replaced 2026-12-02, owner decision; before that they were 8x8 placeholder PNGs). They are real radiographs from the openly licensed DenPAR dataset (CC BY 4.0), watermarked "SAMPLE", about 285 to 305 KB each, 1,000 pixels wide. They do not show tooth #4 or the diagnosis, and the "bitewing" is a periapical radiograph standing in for one. Source, credit and changes: [`../../sample-images/ATTRIBUTION.md`](../../sample-images/ATTRIBUTION.md). **These five files are CC BY 4.0, not Apache 2.0.** The URLs are still synthetic `example.org` addresses; for a live retrieval test the files must be served from a real address.
- `arex-provenance-radiographs` carries a **placeholder signature**: the ARex Provenance profile requires `signature` (min 1), but a valid detached JWS cannot be committed here. `signature.data` is not a valid JWS and must be regenerated at test time.

## I6 content (patient access, CARIN Blue Button 2.2.0)

I6 is the **payer's view** of Joe for a patient-facing app (narrative: [`uc07-i6-patient-access.md`](../../../use-cases/UC07-Texas-Medicaid-Pediatric-RootCanal/uc07-i6-patient-access.md)). It lives apart from the providers' resources on purpose: a payer holds its own record of a member, so the I6 copies have their own ids (`-payer`, and `-c4bb` for the EOBs) and nothing in base, durable, I1, I2 or I4 was changed. They carry the profiles the Oral EOB must point at (`C4BB-Patient`, `C4BB-Coverage`, `C4BB-Organization`, `C4BB-Practitioner`, all `|2.2.0`); the existing UC07 resources carry US Core profiles and are not C4BB-conformant, which is why they are not reused.

- **EOBs:** `eob-pediatric-evaluation-c4bb` (2026-07-08; D0140, D0220 on tooth #4, D0270; billed by Dr. Parker) and `eob-restorative-treatment-c4bb` (2026-07-22; D3320, D2950, D2740, all tooth #4; billed by Dr. Garcia, with Dr. Parker as referring provider and `insurance.preAuthRef` = the I2 authorization number). Both are `C4BB-ExplanationOfBenefit-Oral|2.2.0` (the **financial** profile), `status: active`, `outcome: complete`, paid. Service dates, CDT codes, tooth and diagnoses are read from the I1 and I4 fixtures, not retyped.
- **How a client matches payer to provider:** [`crosswalk.json`](interactions/interaction-06/crosswalk.json) lists, for every payer-side resource and every EOB line, the provider-side resource and the **business key** to match on (Medicaid beneficiary ID, payer ID, NPIs, CDT code + date + tooth + rendering NPI, the authorization number). Match on the keys, never on ids or the `-payer` suffix.
- **How an app finds the member:** by the payer's **online member ID** (`patientAppEntry` in the crosswalk). It is on the payer's `Patient` only and on no provider-side resource.
- **Bundle:** `interaction-06-bundle.json` is a **transaction** Bundle, **not cumulative** (only the 9 payer-side resources), every entry a `PUT`, idempotent. **`fullUrl`s are absolute** (`https://dentaquest.example.org/fhir/<Type>/<id>`, a synthetic host), not UUIDs like the other UC07 bundles: relative references resolve against the `fullUrl` of the entry that holds them, and the Blue Button profiles' invariants (for example that a care-team provider `resolve()`s to a Practitioner) need them to resolve inside the Bundle. It assumes nothing else is loaded and depends on no durable or base fixture. Load it into a server of its own for patient-app testing; its ids do not collide with I1, I2 or I4.

## I6 values not in the narrative (ASSUMPTIONS)

- **All money is synthetic**, drafted for owner review, not DentaQuest rates: pediatric claim submitted $130, benefit $88, discount $42; restorative claim submitted $2,260, benefit $1,530, discount $730; paid to provider equals the benefit; member liability $0 (Medicaid). Each EOB says so in `processNote`.
- **Dates:** claims received 2026-07-23 (from I5), adjudicated 2026-07-27, posted to the Patient Access API and paid 2026-07-28.
- **In network, place of service 11, `payee` = the provider, `outcome: complete`:** the simplest consistent reading of a paid Medicaid dental claim.
- **Diagnoses:** the two ICD-10-CM codes from the I1 `Condition`s (K02.53 principal, K04.7 secondary) on both claims.
- **The online member ID** (`https://dentaquest.example.org/fhir/online-id`, `DQ-ONLINE-TX-0038211`) is synthetic. Its type is text only (`Payer online member ID`) because no standard code names it.
- **Version:** CARIN Blue Button **2.2.0** was chosen by the owner. The repository cited the IG without a version. 2.2.0 depends on US Core 6.1.0 and 7.0.0.
- **Guardian access** (Linda acting for Joe, 16) is **not modeled**: no payer-side `RelatedPerson`, no proxy relationship. Open item in the companion guide.

## Medical history and medications (in I1, owner-supplied 2026-11-30)

Joe has asthma and takes three medications. They are on his record at Dr. Parker's practice, so they live in `interactions/interaction-01/` and travel with the referral (`servicerequest-referral.supportingInfo`, in both the I1 version and the completed I4 version). Every cumulative Bundle carries them.

| File | What it is |
|---|---|
| `condition-asthma` | Asthma, ICD-10-CM J45.909, a problem-list item, reported by Joe's mother. Onset and severity are not recorded. |
| `medicationstatement-fluticasone`, `medicationstatement-montelukast`, `medicationstatement-albuterol` | Fluticasone and montelukast as daily controllers; albuterol as the rescue inhaler (as needed). RxNorm **ingredient** codes 41126, 88249, 435 (looked up in RxNav on 2026-11-30). No strength, dose or product is stated, because none was given. US Core 6.1 has no MedicationStatement profile, so these are base FHIR. |

**Bundle counts after this change:** I1 41 entries (was 37), I2 54 (was 50), I4 66 (was 62). **Not changed:** the plan's records (Provider Access, interaction 6) and the clinical-notes document text, which do not mention asthma. A system pinned to an earlier commit of this repository still gets the earlier Bundles.

## I3 content (the consultation: eligibility re-checked, guardian consent) — added 2026-11-30, owner-approved

Four new resources.

| File | What it is | What is NOT from the narrative |
|---|---|---|
| `encounter-consult` | The 09:30 consultation with Dr. Garcia, booked by `appointment-consultation`. Participants: Dr. Garcia and Linda Castle. He reviews the history and medications received with the referral. | End time 10:00 is the narrative's next event, not a recorded duration. |
| `consent-joe-castle-treatment` | Guardian consent. **The narrative's test:** the consenting actor is the `RelatedPerson` Linda Castle, not the patient, and `provision.code` ties the consent to D3320, D2950 and D2740. | Date only (no time given). The category reuses the LOINC code the UC03 consent uses. Actor roles are text: no role code was verified. |
| `coverageeligibilityrequest-consult`, `coverageeligibilityresponse-consult` | The eligibility re-check at the time of service, **kept as FHIR records at the owner's direction (2026-11-30)**. The narrative does this with an X12 270/271; no X12 content is reproduced. | The 09:35 time, and every benefit value below. |

### Benefit values in the eligibility answer (synthetic, owner asked for amounts and limits from industry knowledge)

**These are not DentaQuest's or Texas Medicaid's published schedule.** They follow how children's Medicaid dental benefits generally work: no annual dollar maximum and no cost sharing for a member under 21, with limits on how often a service is paid.

| Benefit | Allowed | Used |
|---|---|---|
| Dental benefit, 2026 benefit year | No annual dollar maximum; deductible 0; copayment 0 | 96.00 USD paid (the 2026-01-20 recall visit) |
| D0120 periodic evaluation | 2 per year | 1 |
| D1110 prophylaxis | 2 per year | 1 |
| D1206 fluoride varnish | 2 per year | 1 |
| D0274 bitewings | 1 per year | 0 |
| D3320 root canal, premolar | Plan pays 565.00; 1 per tooth per lifetime; prior authorization on file | 0 |
| D2950 core build-up | Plan pays 175.00; 1 per tooth every 5 years; prior authorization on file | 0 |
| D2740 crown | Plan pays 790.00; 1 per tooth every 5 years; prior authorization on file | 0 |

The three "plan pays" amounts are the ones the plan's interaction-6 EOBs already show. The 96.00 is new and invented. The benefit category, type, term, unit and network codes were checked against `hl7.terminology.r4` 6.2.0.

**Not authored, on purpose:** a new version of `task-referral` for this interaction (no ODE sub-status for "in treatment" was verified).

**`interaction-03-bundle.json`** is a transaction Bundle, cumulative: the 54 entries of the interaction-2 Bundle, the 4 resources above, then `encounter-treatment` and the three procedures from `interaction-04/` (62 entries, every one a `PUT`). New `fullUrl`s are UUID v5 of `urn:ohia:uc07:Type/id`. **`interaction-04-bundle.json` still contains no I3 resources.**

**Checked:** every relative reference in the Bundle resolves inside it. **Not checked:** the HL7 validator was not run on these files.

## I5 content (billing two practices) — added 2026-11-30, owner-approved

Two claims-sharing `ExplanationOfBenefit` records in `interactions/interaction-05/`, in the same shape as the UC04a and UC02b claims-sharing records (profile `ode-dental-claim`, `status` `draft`, `outcome` `queued`: the claim as the practice submitted it, before the plan answers). The 837D and 835 themselves are X12 and are **not** reproduced.

| File | Claim | Lines and charges (USD) | Total |
|---|---|---|---:|
| `eob-pediatric-claims-sharing` | Dr. Parker's practice, 2026-07-23 08:00, services of 2026-07-08 | D0140 62, D0220 38, D0270 30 | 130 |
| `eob-restorative-claims-sharing` | Dr. Garcia's practice, 2026-07-23 08:30, services of 2026-07-22, tooth #4, **`insurance.preAuthRef` `TX-DQ-PA-2026-061204`** | D3320 850, D2950 260, D2740 1,150 | 2,260 |

- **Amounts are made up (owner, 2026-11-30: "make up a reasonable amount").** They are the same submitted charges the plan's interaction-6 EOBs already show, so the practice's claim and the family's EOB agree. The plan's payment (88 and 1,530, nothing owed by the family) is on the interaction-6 EOBs, not here.
- Each claim points at its three `Procedure` records and at the referral; the restorative claim also points at `claimresponse-pa-approval`.
- **ASSUMPTIONS:** the identifiers `CS-2026-UC07-PED` and `CS-2026-UC07-REST`; place of service 11 on every line; both diagnoses on both claims.
- **`interaction-05-bundle.json`**: transaction, cumulative, 72 entries (the 66 of the interaction-4 Bundle, the 4 interaction-3 resources, the 2 claims). Every relative reference resolves inside it. The HL7 validator was not run.

## Bundle semantics (CLAUDE.md section 6)

**`interaction-04-bundle.json`** is a **transaction** Bundle, **cumulative** (13 UC07 durable files + base + I1 + I2 + I4: 66 entries), every entry a `PUT`, idempotent, and **it contains no I3 resources**. The I4 `servicerequest-referral` and `task-referral` supersede the I1 and I2 versions (same ids), so the earlier versions are not in this Bundle; loading the I2 Bundle then the I4 Bundle replaces them in place.

**`interaction-02-bundle.json`** is a **transaction** Bundle, **cumulative** (13 UC07 durable files + base + I1 + I2: 54 entries), every entry a `PUT`, idempotent. **Supersession:** the I2 `task-referral` has the same id as I1's, so the I2 Bundle contains only the I2 version and does not contain I1's. Loading I1's Bundle then I2's replaces the Task in place. Loading both folders' files individually would collide on that id. Same isolation rule as I1. The CDS Hooks discovery file is not a FHIR resource and is not in the Bundle. Unavailable here: the CRD, DTR and PAS endpoints and the ARex content server.

The I1 description follows.

`interaction-01-bundle.json` is a **transaction** Bundle, **cumulative** (the 10 UC07 durable files + base + I1), every entry a `PUT` to `ResourceType/id`, so loading is **idempotent**. It assumes an empty or reset server (do not load it beside UC02a in one unpartitioned server, per the repository's isolation rule). `fullUrl`s are valid lowercase UUIDs (v5, deterministic); references inside resources stay relative (`Type/id`). It does **not** include external services: the ARex content server, the payer CRD/DTR/PAS endpoints, or any X12 clearinghouse.

## I1 values not in the narrative (ASSUMPTIONS)

- Referral identifier `REF-2026-UC07-001` (the narrative names none).
- Referral `authoredOn` 10:15 (the narrative's transmission time) and notification 10:16; evaluation start 09:30; no encounter end time.
- ARex manifest expiry (14 days after publication, borrowed from the I2 window) and manifest identifier `MAN-2026-0708-0001`.
- Coverage `class` value `TX-MEDICAID-DENTAL`.
- No practice street addresses (the narrative gives none).
- DICOM UIDs are synthetic `2.25.*` values; no DICOM objects exist.

## Modeling choices to confirm

- **Referral code:** the first requested service (D3320) is in `ServiceRequest.code`; D2950 and D2740 are in `orderDetail`. One `ServiceRequest` carries the three-procedure plan, as the narrative describes.
- **ICD-10 K02.53** for the caries finding is as written in the narrative; the project notes it needs a dentist's confirmation (K02.63 may fit better).
- **Tooth code:** ADA Universal `4`, displayed as "Permanent maxillary right second premolar tooth" (the display the terminology requires, per the HL7 validator; UC02a's files display the bare number, and those files were not validated here).
- **Guardian:** `RelatedPerson.relationship` carries v3-RoleCode `MTH` and `GUARD`.
- **Single `Task`**, per CLAUDE.md section 7; `owner` is not set at I1.
- **DiagnosticReport** is coded with CDT (D0220, D0270), not LOINC, per the narrative.

## Notes moved out of resources

R4 `Organization` and `Coverage` have no `note` element, so these were removed from the resources and are recorded here:

- **`Organization/org-pediatric-dental-tx`** — UC07 referring practice (Dr. Mary Parker). Fictional practice; NPI is synthetic (UC07 narrative, Appendix A). Street address is not given in the narrative and is intentionally omitted.
- **`Organization/org-restorative-dental-tx`** — UC07 receiving practice (Dr. Max Garcia). Fictional practice; NPI is synthetic (UC07 narrative, Appendix A). Street address is not given in the narrative and is intentionally omitted.
- **`Organization/org-dentaquest-tx`** — UC07 payer. Real organization used as the payer identity; one of the Texas HHSC-contracted dental plans. Payer ID CX014 is the clearinghouse routing ID per the UC07 narrative. A payer carries no NPI. The endpoint is synthetic. This is a NEW record, separate from the existing org-dentaquest (UC02a), so UC02a's file is not edited; consolidating the two is a follow-up.
- **`Coverage/coverage-joe-castle-dentaquest`** — Medicaid (not CHIP); Texas Health Steps (EPSDT) eligible. Coverage period 2026-01-01 to 2026-12-31, status active (UC07 narrative). The class value TX-MEDICAID-DENTAL is an ASSUMPTION: the narrative gives no plan identifier.

## Validation (what was run, and what was not)

### I4

- **Structural checks** (author's script, not committed; no negative control was run): 62 files parse; file name equals `id`; no duplicate ids in the cumulative scope; all references and canonical references resolve; Bundle entries `PUT` with matching URLs (62 entries); all ARex entries (I1, I2, I4) match their payload files by SHA-256 and size; the post-op manifest, its `ImagingStudy` and the I1 manifest share the referral id and a search by it returns exactly those two manifests; three procedures on tooth #4 with the PA number traced; the `ClinicalImpression` summary and the thank-you text are the narrative's text verbatim; the thank-you is referenced by no clinical resource and is not a `Task.output`; the referral `Task` and `ServiceRequest` close with the same ids; the timeline is in narrative order and the push is five minutes before the referral closes. All passed.
- **HL7 FHIR Validator** (R4 4.0.1, `hl7.fhir.us.core#6.1.0`, the ARex profiles, `hl7.fhir.us.davinci-pas#2.2.1`; terminology **off**; `-allow-example-urls true`) on the cumulative I4 Bundle: **3 errors, 344 warnings, 41 information messages.** The 3 errors are PAS finding 1 (CDT on the I2 `Claim`); **none comes from an I4 resource.** The I4 resources raise only the known classes: CDT not checkable with terminology off, the ODE profiles and sub-status code system not found, the unreachable synthetic `example.org` attachment URL, and no US Core Encounter Type code on the treatment `Encounter` (as on I1's). The ARex manifest, entry and Provenance validate against the ARex profiles with no messages beyond those.
- **NOT validated:** the ODE profiles and the `outcome-final` sub-status; CDT, ICD-10 and DICOM codes; clinical correctness; no ARex content was actually retrieved.

### I2

- **Structural checks** (author's script, not committed; I1's checks plus I2 ones): 50 files parse; file name equals `id`; no duplicate ids in the cumulative scope; all local references and the three canonical references resolve; Bundle entries `PUT` with matching URLs, 50 entries; ARex digests and sizes match the files; the Claim's identifier equals the manifest's `businessIdentifier` and the Claim references the manifest `List`; 3 lines D3320 / D2950 / D2740 on tooth #4 with K02.53 + K04.7; one ClaimResponse result per Claim line; the PA window is exactly 180 days; the timeline is in narrative order; the DTR Task closes at approval; every QuestionnaireResponse `linkId` exists. All passed. These check internal consistency of data I wrote; no negative control (a deliberately broken copy) was run.
- **HL7 FHIR Validator** (R4 4.0.1, `hl7.fhir.us.core#6.1.0`, the ARex profiles, `hl7.fhir.us.davinci-pas#2.2.1` with its dependencies including US Core 7.0.0; terminology **off**; `-allow-example-urls true`) on the cumulative I2 Bundle: **3 errors, 257 warnings, 30 information messages.** The 3 errors are PAS finding 1 (CDT). A first run also found 3 relative-canonical errors in my own files (fixed by giving the `Library` and `Questionnaire` absolute `url`s). Warnings are the I1 classes plus X12 / CDT code systems that cannot be checked with terminology off, the extensible-binding warning from the local category, and two ODE canonicals not found.
- `QuestionnaireResponse` was checked against its `Questionnaire` in a separate run (the validator does not resolve it from inside the Bundle): **0 errors**, one narrative warning.
- **NOT validated:** X12 value sets (category, role, report type, review action, request / certification type) and ICD-10 / CDT codes; the ODE profiles; the PA rule is not executed (stub Library); no CRD, DTR or PAS service was called; the ARex content URLs are synthetic and unreachable, so digests were checked against the local files only. **Clinical correctness** was not assessed.

### I1

- **Structural checks** (author's script, not committed): all files parse; file name equals `id`; no duplicate logical ids; every local reference resolves; Bundle entries are `PUT` with matching URLs; entry count recomputed (37); NPIs pass the Luhn check; ARex digests and sizes match the payload files; each `ImagingStudy.identifier` matches the manifest's business identifier. All passed.
- **HL7 FHIR Validator** (R4 4.0.1, `hl7.fhir.us.core#6.1.0`, the ARex profiles from the IG, terminology **off**, `-allow-example-urls true` because this data is synthetic by design): **0 errors, 169 warnings, 18 information messages.**
- **What the warnings are:** best-practice notes (relative references versus the UUID `fullUrl`s; resources without narrative); code systems that could not be checked with terminology off (including CDT, NUCC taxonomy and BCP-47); two ARex content URLs the validator could not fetch (synthetic hosts).
- **NOT validated:** the **ODE profiles** (`ode-dental-to-dental-referral`, `ode-referral-task`) — the validator could not find them, so the referral and the Task were checked against the base resources only; the ODE profile source is unbuilt FSH. **CDT, NUCC and BCP-47 codes** were not checked. **Clinical correctness** was not assessed.
- `fullUrl` form: UC04a's bundle uses `urn:uuid:Type-id`, the same form the validator rejected as "not a valid UUID" in this folder's first draft. Other bundles were not validated here. UC07 uses valid UUIDs.

### I6

- **What was run** (`interactions/interaction-06/check_interaction_06.py`, committed; `--c4bb hl7.fhir.us.carin-bb-2.2.0.tgz` from <https://packages.simplifier.net/hl7.fhir.us.carin-bb/2.2.0>): 432 checks, 0 failed. All files parse with the expected `resourceType`; every local reference resolves; ids are unique and collide with no other UC07 fixture; the Bundle is a transaction of `PUT`s that match the files exactly; every match key in the crosswalk is present on both sides; each EOB line matches its provider-side `Procedure` on CDT code, date, tooth and rendering NPI; the prior authorization number matches the I2 `ClaimResponse`; the amounts add up and member liability is zero; the online member ID is on the payer `Patient` only; and, against the **published 2.2.0 package**, every required element, the required slices, the fixed patterns and every required binding whose value set lists its codes. The profiles' own **error invariants** are written out as checks too (found by reading them out of the package): `meta.lastUpdated` on every resource, NPI length and check digit, care-team providers being Practitioners, at most one focal insurance, the patient name and coverage member-ID rules, and profile versions pinned to `|2.2.0`. **Reading those invariants found a real defect in the first draft**: the payer-side `Organization` copies had no `meta.lastUpdated`, which the validator would have reported as an error. It is fixed.
- **Controls:** the check was run against eighteen deliberately broken copies (a required element removed, a CDT code, a tooth, a total, the authorization number, the online ID, a code outside a value set, an unpinned profile, a missing slice, a missing `lastUpdated`, a bad NPI check digit, an Organization as care-team provider, two focal insurances, urn:uuid full URLs, a nameless patient, and others); each failed on exactly the intended check.
- **NOT run: the HL7 FHIR Validator.** The script is not the validator: it does not check invariants, FHIRPath, US Core, or any external terminology (CDT, ICD-10, place of service, ADA tooth codes, the claim-type and adjudication code systems from terminology.hl7.org). Run the validator (R4 4.0.1, `hl7.fhir.us.carin-bb#2.2.0`, `hl7.fhir.us.core#6.1.0`) before relying on these resources as conformant.
- **NOT reviewed:** the synthetic amounts, with the owner; clinical correctness.
