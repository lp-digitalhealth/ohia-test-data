# UC03-I5: Claim Data

**Corresponds to:** 2026-08-14.

**Setting:** Cornell Scott-Hill Health Center → Gainwell

## What happens

Dr. Watson's practice prepares the claim data for the August 13 visit:

- `D0150` comprehensive oral evaluation
- `D0272` two bitewings
- `D1330` oral hygiene instructions

The dental benefit pays. Gainwell processes the claim for the state.

`D4341` is not on it. The treatment is ordered, not done, and the plan has not decided yet.

## What Timothy's Parent Sees (patient-facing)

Nothing.

## Key resources exchanged in this interaction

| Resource | Content |
|---|---|
| `ExplanationOfBenefit` | Three services, with the rendering and referring providers |

## Why this matters for testing

1. The claim data has only completed services.
2. The services carry CDT codes and no diagnosis code.
3. The insurer is Gainwell, not BeneCare or CTDHP.

## What's deliberately NOT part of this interaction

- X12 837D and 835.
- The well-child visit, billed to the medical benefit.
