# OHIA Connectathon Test Materials

**See `CLAUDE.md` at this folder's root for the project state and the settled modeling decisions (Git history is the record of past edits).** This README gives a quick structural orientation only.

```
/
├── CLAUDE.md              Authoritative project state — read this first.
├── use-cases/             Narrative documents. Written to be understandable by
│                          clinicians and non-technical stakeholders. The clinical
│                          story is documented as numbered ENCOUNTERS (real visits),
│                          but test data is organized by INTERACTION — see CLAUDE.md
│                          for why these are two different axes.
├── fhir-resources/        The actual loadable FHIR content, organized by interaction.
├── 360x/                  IHE 360X referral messages, documents and packages, with checks.
├── npi/                   The one list of test NPIs, with its generator and validator.
├── hl7v2/                 Sample HL7 v2 messages, same interaction organization.
└── companion-guides/      Prep guidance + readiness checklists per use case.
```

**Cross-repo feedback** (proposed changes to repos this project doesn't own, e.g. `ode-360x-adapter`, `ohia-fhirr4-scratchpad`) is delivered separately, outside this repo — see `CLAUDE.md` section 3.
