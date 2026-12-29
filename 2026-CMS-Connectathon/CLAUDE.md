# CLAUDE.md — OHIA CMS Connectathon Test Data

**Document version:** 7.8  
**Updated:** 2026-12-25 (UC01 follows its new use case)  
**Scope:** `2026-CMS-Connectathon/`

This file is the working guide for AI-assisted contributions to the CMS Connectathon dataset. Read it before making changes. Update it only when project state, durable architecture, or a settled modeling decision changes.

Git history is the authoritative record of prior edits. Do not use this file as an exhaustive session transcript.

## 1. Project purpose

This folder contains loadable interoperability test data and supporting artifacts for OHIA CMS Connectathon scenarios. A participant should be able to:

1. read a clinician-friendly use case;
2. identify the interaction they want to test;
3. load the required fixtures;
4. execute or simulate the exchange; and
5. validate the expected FHIR, HL7 v2, CDS Hooks, payer, and imaging behavior.

FHIR content targets **FHIR R4**.

The separate `2026-usrealm-testdata/` folder at the repository root is not part of this dataset and must not be modified as a side effect of CMS scenario work.

## 2. Current project state

Counted on 2026-12-29. Loadable purpose-built FHIR fixtures exist for eight scenario variants, plus two patient charts:

| Scenario | Folder under `fhir-resources/purpose-built/` | Interactions present | JSON files |
|---|---|---:|---:|
| UC01 | `uc01-medical-to-dental/` | 4 | 64 |
| UC02a | `uc02a-surgical-extraction/` | 5 | 37 |
| UC02b | `uc02b-commercial-implant/` | 5 | 36 |
| UC03 | `uc03-pediatric-referral/` | 5 | 69 |
| UC04a | `uc04a-teledentistry-commercial/` | 5 | 50 |
| UC05 | `uc05-sleep-apnea/` | 4 | 91 |
| UC07 | `uc07-pediatric-rootcanal/` | 6 | 91 |
| UC08A | `uc08-kidney/` | 5 (interactions 2 to 6) | 78 |
| Patient charts | `g10-patient-api/` (Joe Castle, Sarah Okonkwo; US Core read-only) | n/a | 121 |

The CMS folder contains 797 JSON files, 45 of them with "bundle" in the name. Treat those numbers as descriptive, not contractual; recompute them before publishing a release or claiming parity.

**Narrative only, no fixtures:** UC02 Texas Medicaid bridge, UC04b, UC06, UC08B, and UC08A interactions 1 and 7.

Do not describe the repository as early-stage or claim that only UC01 Interaction 1 is built. Those statements are obsolete.

## 3. Repository structure

```text
2026-CMS-Connectathon/
├── CLAUDE.md
├── readme.md
├── companion-guides/
│   ├── README.md
│   ├── stakeholder-matrix.md
│   ├── UC01-companion-guide.md
│   ├── UC01-readiness-checklist.md
│   ├── UC02a-companion-guide.md
│   ├── UC02b-companion-guide.md
│   ├── UC03-companion-guide.md
│   ├── UC03-readiness-checklist.md
│   ├── UC04a-companion-guide.md
│   ├── UC05-companion-guide.md
│   ├── UC05-readiness-checklist.md
│   ├── UC07-companion-guide.md
│   ├── UC07-readiness-checklist.md
│   ├── UC08-companion-guide.md
│   └── UC08-readiness-checklist.md
├── fhir-resources/
│   ├── durable/
│   ├── purpose-built/      (one folder per scenario, and g10-patient-api/)
│   └── sample-images/      (CC BY 4.0, see ATTRIBUTION.md)
├── 360x/                   (UC08A: messages, documents, packages, the practice's own records, and the checks that run on them)
├── hl7v2/                  (UC01 only, one order)
├── npi/                    (the one list of test NPIs, with its generator and validator)
├── validation/             (HL7's FHIR validator in the build, and the list of open errors)
└── use-cases/              (UC01 to UC08)
```

Cross-repository proposals do not belong here. Changes for repositories such as `ode-360x-adapter` or `ohia-fhirr4-scratchpad` must be delivered and tracked in those repositories.

## 4. Encounter and interaction are different concepts

Never use these terms interchangeably.

- **Encounter:** a real clinical visit or event in the narrative.
- **Interaction:** a testable interoperability exchange.

The clinical story can contain encounters that do not need dedicated test fixtures. A single interaction can also span more than one encounter.

Use-case documents explain the clinical story. FHIR and HL7 v2 folders are organized by interaction. Companion guides connect the narrative to the technical fixtures.

## 5. FHIR fixture tiers

The three-tier structure is settled:

| Tier | Location | Contents | Reusable? |
|---|---|---|---|
| Durable | `fhir-resources/durable/` | Organizations, practitioners, locations, endpoints, insurance plans, payer rules, CDS Hooks discovery configurations, and other reusable infrastructure | Yes |
| Use-case base | `fhir-resources/purpose-built/<scenario>/base/` | Patient, coverage, consent, PractitionerRole, subscriptions, and other episode-level state | No |
| Interaction | `fhir-resources/purpose-built/<scenario>/interactions/interaction-0N/` | Encounter, ServiceRequest, Task, Observation, Condition, Provenance, Bundles, and other exchange-specific resources | No |

`PractitionerRole` is normally use-case base data, not durable data, because the clinician-organization-specialty-location relationship can vary by scenario even when the Practitioner is reusable.

## 6. Bundle conventions

Interaction Bundles should make their intended execution semantics explicit.

Before adding or rebuilding a Bundle, confirm:

- the Bundle type;
- whether it is cumulative or contains only the current interaction;
- whether it assumes durable and base fixtures are already loaded;
- how earlier versions of the same logical resource are superseded;
- whether request entries use `POST`, `PUT`, conditional create, or another method;
- whether the Bundle is intended to be idempotent; and
- which external services remain outside the Bundle.

Do not call a Bundle “self-contained” without qualifying what that means. A Bundle can include all required FHIR metadata while still depending on external CDS Hooks, SMART, payer, DICOMweb, or messaging services.

Some scenario variants reuse logical IDs. Assume scenarios must be loaded into isolated servers or reset environments unless the fixture set explicitly guarantees global ID uniqueness.

## 7. Referral and Task modeling

A referral request and its coordination state are distinct but related concepts:

- `ServiceRequest` represents the requested clinical service.
- `Task` represents coordination, fulfillment, and workflow state.

Do not create multiple coordination Tasks for one request merely to represent every sub-step. Existing scenarios generally use a single coordination Task whose status, business status, output, notes, and ownership evolve over time.

### Who holds the referral and who may change it (settled 2026-12-21)

The referral is **pushed as a copy**. A dental practice system cannot realistically read a referral from the referrer's server, and many referrers (a 360X medical record system, for one) have no FHIR server to read from. HL7 Clinical Order Workflows requires the request to stay on the originator's server only "where FHIR servers are prevalent and where resources are discoverable", which is not the case here; it also describes sending the Task and a copy of the request together and tracking them by a shared identifier. That is what these fixtures model, with `urn:ohia:referral-id` as the shared identifier.

- The referrer's own system is the source of truth for the `ServiceRequest`, in whatever format it keeps it.
- The referrer sends the `ServiceRequest` copy and the coordination `Task` together in one Bundle.
- **The receiving practice never changes the `ServiceRequest`.** It reports acceptance, progress, results and completion on the `Task` (`status`, `businessStatus`, `output`).
- **Only the referrer changes the `ServiceRequest`** (to `completed` or `revoked`), and it may send the changed copy.
- "The receiving practice" may be a system acting for it: a vendor cloud service, a health information exchange, or the 360X bridge.

What this means in the fixtures:

- A Bundle the treating practice sends to close the loop carries the referral **unchanged** (`active`) beside the completed `Task`. In UC03, UC04a and UC07 that is the interaction 4 Bundle.
- A file named `servicerequest-referral-completed.json` is the **referrer's** update, made after the closing Bundle arrives. It is not something the treating practice sends.
- Later interactions (for example interaction 5) show the referral as `completed` because the referrer has completed it by then.
- In UC01 the closing Bundle is interaction 3 and the referrer's `completed` referral appears from interaction 4. UC05 has no later interaction, so its `completed` file is in no Bundle. In UC05 the dental practice completes the `Task` on May 18 and the referrer completes the `ServiceRequest` on May 25, after its own follow-up test: results the referrer produces do not go in `Task.output`. A Bundle never holds two versions of one resource.

`Task.owner` should represent the responsible accepting party only when ownership is established. Do not populate it prematurely at initial intake.

Use `PractitionerRole` when requester or performer context depends on both clinician and organization.

Not every informal clinician exchange deserves a standalone `Communication` or `CommunicationRequest`. A note or annotation can be the more faithful model when the exchange is informal and embedded in an established workflow. Preserve discrete clinical results as formal resources when appropriate.

### Addresses and status codes (owner, 2026-12-22)

Profiles, the referral status code system and the subscription topic use the guide's address, `http://hl7.org/fhir/us/ode`. Referral `Task.businessStatus` uses `referral-sent`, `received`, `scheduled`, `accepted`, `declined`, `pa-approved`, `interim-results`, `appointment-booked`, `appointment-noshow`, `outcome-final` and `cancelled`. There is no `in-progress` business status: `Task.status` says it. The claims-sharing EOBs declare no profile: the guide has no claim profile.

### Guide profiles on the records that travel with a referral (2026-12-23)

| Record | Profile |
|---|---|
| A document sent or returned | `ode-referral-documentreference` |
| An intraoral photo (LOINC 72170-4) | `ode-intraoral-photo-documentreference` |
| A visit that took place because of the referral (`basedOn` points to it) | `ode-encounter` |
| A clinical finding | `ode-observation` |

- They are listed beside the US Core profile, where a record already named one.
- Not used on: the visit before a referral, tobacco status, the UC01 radiation dose (no established code), ARex manifest entries (they follow ARex) and `g10-patient-api/` (US Core only).
- Insurance and a decided prior authorization go in `ServiceRequest.insurance`, not `supportingInfo`. Both are optional: UC01 has neither, on purpose.
- `DocumentReference`, `Encounter`, `Coverage` and `Subscription` have no `note` in FHIR R4. Explanations go in `description` (documents) or the narrative `text`.
- Where US Core needs a document type and no code is verified, use its `UNK` code with `type.text`.

## 8. Dental imaging architecture

Imaging is a first-class test pattern, not an incidental attachment.

The standing technical model is:

```text
CDex exchange pattern
        ↓
FHIR ImagingStudy / DocumentReference metadata
        ↓
DICOM / DICOMweb / WADO-RS image retrieval
```

Important rules:

- `ImagingStudy` does not contain image pixel data.
- DICOM Study, Series, and SOP Instance UIDs identify the imaging objects.
- `ImagingStudy.endpoint` can identify a DICOMweb or WADO-RS endpoint.
- `DocumentReference` can describe radiographs, periodontal charts, intraoral images, and related documents, but it must not be used to pretend that large DICOM studies are embedded when they are not.

Transport is direction-dependent:

- **Medical-involved exchange:** use a separate attachment push when the medical participant exposes no inbound pull capability.
- **Dental-to-dental exchange:** use support-a-pull, allowing the receiver to retrieve the requested content.

Do not re-derive this choice for every scenario. Confirm the participants and apply the established direction rule.

### ARex (owner, 2026-12-24)

ARex has been accepted by FAST, HL7's FHIR at Scale Taskforce, to become an HL7 specification, and OHIA adopts it on that assumption. Use it for an image a provider sends to a payer, for any document that needs to be transferred, and for an image that is not DICOM (UC04a's phone photos). Between two dentists, DICOM radiographs go by SMART Imaging Access (WADO-RS), with an ARex copy as the fallback (owner, 2026-12-27; UC07 is the first). The validator checks ARex files against the copy of ARex 0.2.0 in `validation/arex/`.

## 9. Implementation-guide discipline

Do not infer profile behavior from resource names or from a different implementation guide.

For every profile-dependent change:

1. identify the exact FHIR and package version;
2. verify the profile, extension, cardinality, terminology binding, and invariant in the published package or official source;
3. distinguish required conformance from local test conventions;
4. document accepted warnings or known limitations; and
5. avoid fabricating elements that do not exist in FHIR R4.

Implementation guides exercised across the repository can include US Core, CRD, DTR, PAS, CDex, 360X, ODE, SMART App Launch, CARIN Blue Button, and payer/provider access patterns. Not every guide applies to every interaction.

The stakeholder matrix is the cross-use-case index for relevance. Keep it synchronized with scenario content.

## 10. Terminology and identifiers

Use standard terminology when the code is verified and appropriate. Otherwise, use clearly labeled text rather than an invented or weakly supported code.

When adding coded data:

- verify the system URI and code;
- use display text consistent with the selected code system version;
- document local or proprietary terminology;
- preserve CDT usage restrictions; and
- do not treat a warning-free validator run as proof of clinical correctness.

Sample images are the one exception to "synthetic only" (owner decision, 2026-12-02; photographs added 2026-12-29): de-identified radiographs and clinical photographs that show no face from an openly licensed research dataset may be used when watermarked "SAMPLE" and credited in `fhir-resources/sample-images/ATTRIBUTION.md`. They keep their own license (CC BY 4.0), never Apache 2.0, and never depict a scenario's patient. Do not add an image whose license forbids commercial use or requires share-alike.

Identifiers must be synthetic and deterministic enough for testing. Never commit real member IDs, provider credentials, secrets, access tokens, or protected health information.

### NPIs (owner, 2026-12-24)

`npi/registry.json` is the only source of NPIs. Never type one by hand, and never use a real provider's NPI unless the owner supplies it and confirms permission.

- A test NPI starts with 2: `21` + 7 digits + check digit is a person (Type 1), `29` + 7 digits + check digit is an organization (Type 2). This is our convention, not a CMS rule.
- Type 1 goes on `Practitioner`, Type 2 on `Organization`. `PractitionerRole` links them. The same provider has the same NPI in every file, whatever the resource id.
- Payers get no NPI. They keep their payer identifier.
- For a new provider: `node npi/generate.js individual` (or `organization`), add the entry to the registry, use it, then run the validator.
- After any change: `node npi/validate.js` and `node --test npi/npi.test.js`.
- By hand only: `node npi/check-registry.js` asks the public NPI Registry whether any test NPI was issued.
- A change to Dr. Voss or Dr. Okafor is made in `360x/tools/facts.py`; then rebuild the messages and records.

## 11. Validation requirements

Every change to FHIR content must be checked at multiple levels.

### Minimum automated checks

- Parse every changed JSON file.
- Confirm the expected `resourceType`.
- Resolve local references across durable, base, and interaction fixtures.
- Check Bundle entry request methods and URLs.
- Detect duplicate logical IDs in the intended load scope.
- Recompute Bundle entry counts after rebuilding.
- Validate against FHIR R4 and the exact implementation-guide packages used by the test track. The build does this for every file: see [`validation/README.md`](validation/README.md). An error that is not in `validation/accepted.json` fails it. Only the owner accepts an error.

### Review requirements

- Compare the fixtures with the clinical narrative.
- Confirm dates and status transitions form a coherent timeline.
- Confirm payer, provider, HIE, and administrator roles match the scenario's real administrative model.
- Confirm imaging metadata points to plausible DICOM retrieval infrastructure.
- Confirm no dependency is implied to be bundled when it actually requires a stub or external endpoint.

Never report “all references resolve” or “validation passed” without running the relevant check on the current files.

## 12. Documentation synchronization

A scenario change is incomplete until all affected layers agree:

- use-case narrative;
- durable resource registry;
- base fixtures;
- interaction fixtures;
- transaction or collection Bundles;
- HL7 v2 examples, when applicable;
- companion guide;
- readiness checklist, when applicable;
- stakeholder matrix; and
- relevant README files.

Use relative links and verify that every documented file path resolves.

Do not preserve stale status text in the main guidance. Historical details belong in Git history, release notes, or a dedicated changelog.

### Writing style (owner, 2026-12-24)

Write narratives the way a clinician writes a note. UC08A, UC07, UC05 and UC01 are the examples.

- State findings, decisions, treatment, dates and codes. Then stop.
- Use clinical terms (hypertension, oxygen nadir, titration), not lay paraphrases.
- Do not explain the obvious, comment on the story, or say what someone does not do unless it changes what a tester does.
- Titles name the clinical or data event.

## 13. Working rules for AI-assisted changes

- Read the relevant use case, companion guide, and existing interaction before creating resources.
- Prefer extending an established scenario pattern, but do not copy it blindly when payer, direction, transport, or clinical context differs.
- Keep edits scoped. Do not refactor unrelated scenarios during a focused change.
- State assumptions in documentation or resource notes when they affect test behavior.
- Do not batch-generate clinically meaningful interactions from naming patterns alone.
- Do not invent external API behavior, profile constraints, or code-system values.
- Preserve user-authored material unless the requested change requires editing it.
- Use Git history for provenance; do not append long conversational session logs to this file.

## 14. Definition of done

A change is complete when:

1. the clinical and administrative intent is clear;
2. resources are placed in the correct tier;
3. references and Bundles are rebuilt and verified;
4. profile and terminology choices are supported;
5. documentation and stakeholder mappings are synchronized;
6. synthetic-data and credential safeguards are satisfied; and
7. the repository can be used by a participant without relying on undocumented chat context.

## 15. Current maintenance priorities

The next repository-wide improvements should focus on:

1. adding machine-readable manifests for scenarios and interactions;
2. documenting exact FHIR package versions per Connectathon release;
3. adding repeatable CI validation for JSON, references, Bundles, and profiles;
4. recording accepted validator warnings;
5. making load isolation and logical-ID collision behavior explicit; and
6. separating current project state from historical change logs.

Status on 2026-12-24: 2 and 3 are done for profiles, with the versions in `validation/README.md`; the build does not check references or Bundles beyond what the validator does. Of 4, open errors are recorded, warnings are not. 1 and 6 are not done: there are no manifest files. For item 5, the test server's documents record that scenarios sharing logical ids overwrote each other in one HAPI store; this file's section 6 already says to assume isolated servers.

## Dentists do not code diagnoses, and dental claims are CDT only (settled 2026-12-17, claims 2026-12-24)

**A dentist's dental diagnosis is text. A medical condition has its ICD-10-CM code, and so does any diagnosis made by a physician** (owner, 2026-12-26). Asthma or diabetes keeps its code in a dentist's record or summary too. A physician's diagnosis keeps its code even when it is about the mouth, such as the pediatrician's gingivitis in UC03. Dentists do not assign codes to dental diagnoses (ICD-10-CM or otherwise). A dentist's dental diagnosis in `Condition`, `Encounter.reasonCode`, `ServiceRequest.reasonCode` and similar carries `code.text` only. **A claim, prior authorization, EOB or payer form for a dental plan carries CDT codes and no diagnosis code.** Only a claim to a medical plan carries ICD-10 (UC01, UC05, UC08). A SNOMED CT code may stand beside the words; it is never required, and the guide no longer names SNODENT. UC04a, UC07 and `g10-patient-api/` follow this rule for findings, referrals, encounters and appointments. `validation/test_dental_claims.py` checks every dental claim. UC02a, UC02b and UC03 follow it too. In UC03 the pediatrician's own records keep ICD-10.
