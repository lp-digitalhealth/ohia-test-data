# UC08-I4: Provider Access

**Corresponds to:** 2027-02-04, 09:50.

**Setting:** Humana → Northside Health Center

## What happens

Northside retrieves Angela's medication history from Humana through the Provider Access API.

The history shows Plavix and her six other prescriptions. It does not show aspirin, which she buys over the counter, or the heparin and epoetin alfa she receives at dialysis.

| Medication | Referral | Angela's app | Humana |
|---|---|---|---|
| Clopidogrel (Plavix) | ✓ | ✓ | ✓ |
| Aspirin | ✓ | ✓ | |
| Heparin, epoetin alfa | ✓ | | |
| Insulin glargine, amlodipine, carvedilol, atorvastatin, sevelamer, cinacalcet | ✓ | ✓ | ✓ |

**UC08B:** Medicare returns the history through a provider data API. The Provider Access API in the CMS rule does not apply to Original Medicare, so this path is not confirmed.

## What Angela Sees (patient-facing)

Nothing.

## Key resources exchanged in this interaction

| Resource | Content |
|---|---|
| `MedicationDispense` (seven) | One per prescription |
| `Provenance` | Source Humana |

## Why this matters for testing

1. Northside retrieves a patient's data from her medical plan.
2. The plan returns it because Northside has a treatment relationship with Angela.
3. Northside shows the plan's history apart from Angela's list.
4. Aspirin is in the referral and on Angela's list, and not in the plan's history.

## What's deliberately NOT part of this interaction

- Angela's own list (Interaction 3).
- Cost and payment data.
- Member matching and attribution.

## To confirm

- The content of the history. All seven fills carry one assumed date, 2027-01-12.
