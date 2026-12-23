# UC08-I3: Patient-Supplied Medications

**Corresponds to:** 2027-02-04, 09:45.

## What happens

At check-in, Angela shares her medications with Northside from her app. Her app retrieved them from Dr. Voss's certified EHR through its §170.315(g)(10) API.

Her list shows Plavix and daily low-dose aspirin. It does not show the heparin and epoetin alfa she receives at dialysis, which are in Dr. Voss's referral.

The dental providers consulted for this use case accept a patient's list when it comes from a definitive source. They also want data from a second source. That is Interaction 4.

## Why this matters for testing

1. Northside receives a medication list from a patient app.
2. Northside's system stores Angela's list separately from the payer's medication history and labels the source of each.
3. Angela's list identifies where the app obtained it.

A few apps retrieve records this way today. It depends on information blocking rules being enforced. The content of Angela's list is assumed.

## What's deliberately NOT part of this interaction

- How the app is authorized.
- The payer's medication history (Interaction 4).
- Clinical guidance on medications (Interaction 5).
- A merged medication list.
