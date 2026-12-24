# Companion Guides

One companion guide per use case, each covering all relevant roles in a single file (rather than separate guides per role), so a firm playing multiple roles — or wanting the full picture — has one document to read.

Each guide states what a system needs to be *capable of* and what data it will *send/receive*, without being prescriptive about internal implementation.

## What exists

| Use case | Companion guide | Readiness checklist |
|---|---|---|
| UC01 | [`UC01-companion-guide.md`](UC01-companion-guide.md) | [`UC01-readiness-checklist.md`](UC01-readiness-checklist.md), first encounter only |
| UC02a | [`UC02a-companion-guide.md`](UC02a-companion-guide.md) | none |
| UC02b | [`UC02b-companion-guide.md`](UC02b-companion-guide.md) | none |
| UC03 | [`UC03-companion-guide.md`](UC03-companion-guide.md) | none |
| UC04a | [`UC04a-companion-guide.md`](UC04a-companion-guide.md) | none |
| UC05 | [`UC05-companion-guide.md`](UC05-companion-guide.md) | [`UC05-readiness-checklist.md`](UC05-readiness-checklist.md) |
| UC07 | [in its use-case folder](../use-cases/UC07-Texas-Medicaid-Pediatric-RootCanal/UC07-companion-guide.md) | none |
| UC08 | [`UC08-companion-guide.md`](UC08-companion-guide.md) | [`UC08-readiness-checklist.md`](UC08-readiness-checklist.md) |
| UC04b, UC06 | none | none |

## UC01 readiness checklist — separate document

`UC01-readiness-checklist.md` — built, organized **encounter by encounter** rather than role by role, since responsibilities shift depending on where in the workflow you are. Encounter #1 is fully broken out into two distinct pathways (Request for Treatment / CRD+DTR, and Referral / 360X+bridge), correcting an earlier draft that incorrectly implied the EHR needed FHIR capability for the 360X referral pathway — it only needs HL7v2/C-CDA there; FHIR is entirely the bridge's and PMS's concern for that pathway. Encounters #2–7 not yet built.

## UC02 companion guides

- `UC02a-companion-guide.md` — Texas Medicaid surgical extraction **with** prior authorization. Covers all five interactions (I1 PA wait → I5 claims-sharing), organized by stakeholder in a single file with a full Resource Index.
- `UC02b-companion-guide.md` — commercial dental PPO surgical extraction with immediate-implant option, **no** prior authorization. Covers **all five interactions** (I1 coverage/path → I5 two-procedure claims-sharing). Emphasizes the UC02b-specific points: a CRD service returning a negative/no-PA result, benefit-detail verification (waiting period / annual maximum), the referral originating in I1, the dental-to-dental support-a-pull imaging direction, the project's first `Device` resource (the immediate implant, I3) carried through to the restorative provider (I4), and a two-line-item claims-sharing package in the commercial-payer direction (I5).
