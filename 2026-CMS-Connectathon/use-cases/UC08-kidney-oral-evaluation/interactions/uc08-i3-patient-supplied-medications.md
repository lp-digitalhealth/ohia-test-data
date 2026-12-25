# UC08-I3: Patient-Supplied Medications

**Corresponds to:** 2027-02-04, 09:45.

**Setting:** Angela's app → Northside Health Center

## What happens

At check-in Angela shares her medications from her app. The app retrieved them from Dr. Voss's EHR through its §170.315(g)(10) API.

Her list has eight medications: insulin glargine, amlodipine, carvedilol, low-dose aspirin, clopidogrel (Plavix), atorvastatin, sevelamer carbonate and cinacalcet.

It does not show heparin or epoetin alfa, which she receives at dialysis. Both are in Dr. Voss's referral.

The dental providers consulted for this use case accept a patient's list when it comes from a definitive source. They also want a second source (Interaction 4).

## What Angela Sees (patient-facing)

Her medication list, and the choice to share it with Northside.

## Key resources exchanged in this interaction

| Resource | Content |
|---|---|
| `List` | Eight medications, source Angela, 2027-02-04 09:45 |
| `MedicationRequest` (eight) | Aspirin is marked over the counter and reported by the patient |
| `Provenance` | Obtained from Dr. Voss's EHR, shared by Angela |

## Why this matters for testing

1. Northside receives a medication list from a patient app.
2. The list is stored apart from the plan's medication history, and each is labeled with its source.
3. The list identifies where the app obtained it.

## What's deliberately NOT part of this interaction

- How the app is authorized.
- Humana's medication history (Interaction 4).
- Medication guidance (Interaction 5).
- A merged medication list.

## To confirm

- The content of Angela's list.
- That Dr. Voss's practice uses a certified EHR.
