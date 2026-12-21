# Purpose-built resources (one episode only)

Everything here is specific to a single patient's episode and is **not** reusable across use cases. Each use case is its own folder, and within a use case there are two sub-tiers with different reuse scopes:

| Sub-tier | Folder | Reuse scope | Contents |
|---|---|---|---|
| **Base** | `<uc>/base/` | Reusable *within* this one use case (loaded by every interaction) | `Patient`, `Coverage`, `Consent`, the episode's `PractitionerRole` pairings, patient-app `Subscription` |
| **Per-interaction** | `<uc>/interactions/interaction-0N/` | One integration point only | `Encounter`, `Condition`, `Observation`, `ServiceRequest`, `Task`, `Procedure`, `Device`, bundles, etc. |

Why base is separate from durable: a `Patient` or their `Coverage` is stable across every step of one episode, but it does not carry over to another use case - e.g. Frank Castle is modeled twice, `uc02a/base/patient-frank-castle.json` and `uc02b/base/patient-frank-castle.json`, because his coverage differs between the Medicaid and commercial scenarios. `PractitionerRole` lives in base (not durable) for the same reason: the role *pairing* of clinician + org + specialty + location can vary by use case even when the underlying `Practitioner` (in `durable/`) does not.

## Use cases

| Use case | Folder | Story | Built |
|---|---|---|---|
| **UC01** | `uc01-medical-to-dental/` | Medical-to-dental referral, head & neck cancer (John Smith), with prior auth | I1-I4 |
| **UC02a** | `uc02a-surgical-extraction/` | Texas Medicaid surgical extraction (Frank Castle), **with** prior auth | I1-I5 |
| **UC02b** | `uc02b-commercial-implant/` | Commercial surgical extraction + immediate implant (Frank Castle), **no** prior auth | I1-I5 |
| **UC03** | `uc03-pediatric-referral/` | Pediatric dental referral, Type 1 diabetes (Timothy Jones), CT HUSKY B routed via **Connie HIE**; covered referral (**no PA at referral**) but **D4341 PA fires at the treatment visit (I3)**, no imaging/HL7v2, minor/guardian proxy | I1-I5 |
| **UC04a** | `uc04a-teledentistry-commercial/` | Commercial **teledentistry** referral, acute pulpitis (Sarah Okonkwo), Aetna Dental PPO; virtual origin (**first radiograph at I3, in-office-only, not exchanged**) but **patient-submitted intraoral photos** exchanged at I1 by ARex reference (a manifest of two entries); root canal and composite (I3), closed-loop summary (I4), **two-organization** claims-sharing (I5); **no PA** (commercial), CDex provider-to-provider push, no Plan-Net/HL7v2 | I1-I5 |
| **UC07** | `uc07-pediatric-rootcanal/` | TX Medicaid pediatric dentist-to-general-dentist referral (Joe Castle): root canal, build-up and crown on tooth #4; DentaQuest payer; radiographs as an **ARex manifest plus `ImagingStudy` pointer** (WADO-RS deferred); I1, I2 (prior authorization with CRD/DTR/PAS and an ARex manifest) and I4 (closed loop) so far | I1, I2, I4 |
| **UC05** | `uc05-sleep-apnea/` (a second copy is in `UC05-sleep-apnea/`; see the CMS folder's `CLAUDE.md`, section 2) | Medical-to-dental oral appliance therapy for obstructive sleep apnea | I1-I4 |
| **UC08A** | `uc08-kidney/` | Kidney transplant dental clearance (Angela Brooks), Humana Medicare Advantage. **Draft**; see its [`README.md`](uc08-kidney/README.md) | I2 only |
| **Patient charts** | `g10-patient-api/` | Two complete US Core patient charts (Joe Castle, Sarah Okonkwo), not a use case | n/a |

Each use case's `interactions/README.md` lists its per-interaction resources in detail. Durable dependencies (organizations, clinicians, plans, payer rules) live in [`../durable/`](../durable/); see [`../README.md`](../README.md) for the full library map and load order.

## Loading a single interaction
Each `interaction-0N-bundle.json` is self-contained - it inlines the durable + base + prior-interaction resources it needs (via `urn:uuid` fullUrls and logical `Type/id` references), so one bundle load reproduces the complete state at that interaction without separately loading `durable/` or `base/` first.
