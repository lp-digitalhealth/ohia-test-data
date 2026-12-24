# UC05 Purpose-Built FHIR Resources

This package contains the patient-episode and interaction-specific FHIR R4 resources for **UC05 — Medical to Dental: Oral Appliance Therapy for Obstructive Sleep Apnea**.

## Interaction model

- **Interaction 1:** sleep medicine sends the complete medical-to-dental referral package. The preceding PCP referral and internal sleep testing are context, not separate tested interactions.
- **Interaction 2:** the dental practice accepts the referral, then sends the readiness assessment and E0486 prior-authorization package to the test payer; the payer approves it.
- **Interaction 3:** after fabrication and delivery, the dental practice creates the non-financial claims-sharing package (an `ExplanationOfBenefit` that declares no profile) for E0486. Optional downstream Claim/ClaimResponse/EOB fixtures demonstrate medical-payer submission and adjudication, but the tested repository artifact remains the interoperable claims-ready package.
- **Interaction 4:** the dental practice returns treatment and titration status to sleep medicine and completes the referral `Task`. Follow-up HSAT establishes effectiveness, and the sleep physician closes the referral `ServiceRequest`.

## Tiers

- Four primary care files (`org-`, `loc-`, `endpoint-riverbend-family-health` and `pract-elena-ruiz`) are in `../../durable/endpoints/`. They are required to represent the payer's PCP-referral-chain rule without unresolved references.
- `base/` contains Maya, her coverage, consent, chronic conditions, PCP screening findings (snoring, witnessed apnea, BMI, STOP-Bang score), care team, practitioner roles, two patient subscriptions, and the antecedent PCP-to-sleep referral.
- `interactions/interaction-0N/` contains only resources created or materially updated for that tested exchange, plus a cumulative self-contained transaction Bundle.

## Important modeling rules

- One referral has one `Task`, `task-uc05-dental-referral`. Four files hold its four versions. A Bundle holds only the latest one for its interaction, so the `accepted` version and the completed `ServiceRequest` are in no Bundle.
- Synthetic people and organization names are used. Real Jacksonville addresses may be geographic anchors.
- No real NPI is attached to any synthetic practitioner or organization. The NPIs are test numbers from `npi/registry.json`.
- The sleep physician diagnoses OSA and orders oral appliance therapy. The dentist assesses dental candidacy and delivers/titrates the appliance; the dentist does not diagnose OSA.
- E0486 is the medical/DME claim line. D9947 and D9948 are retained as dental clinical documentation and are not duplicate paid medical lines.
- `ImagingStudy` and `DocumentReference` carry imaging metadata and synthetic retrieval URLs; pixel/scan payloads are not embedded.
- Local UC05 codes are used where a verified standard code was not established, rather than guessing.
- Florida Blue coverage rules, network status, authorization, prices, and adjudication are Connectathon assumptions.

## Counts

- Individual FHIR resource files: 86
- Transaction Bundles: 4
- Total JSON files: 90

What each file is for: [UC05 companion guide](../../../companion-guides/UC05-companion-guide.md).
