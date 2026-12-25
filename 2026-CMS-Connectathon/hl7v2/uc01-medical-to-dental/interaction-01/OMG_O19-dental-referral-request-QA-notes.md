# Notes: UC01 dental referral order (`OMG^O19`)

The v2 order of a 360X referral request (PCC-55), from Fox Chase Cancer Center to Penn Dental Medicine. Checked by [`360x/tools/check.py`](../../../360x/tools/check.py).

**This is the order only.** 360X also requires a clinical document and a package around both. None is built for UC01. For complete requests, see [`360x/`](../../../360x/README.md).

## What each part carries

| Field | Content | Same as in FHIR |
|---|---|---|
| `MSH-4`, `MSH-6` | Sending and receiving organizations, each with its identifier | Organization names |
| `MSH-7` | Time sent, in UTC (10:30 in Philadelphia) | |
| `MSH-21` | `360X` | |
| `PID-3` | Patient number at Fox Chase | `Patient.identifier` |
| `ORC-2`, `OBR-2` | Referral id and who assigned it | `ServiceRequest.identifier`, `Task.identifier` |
| `ORC-12`, `OBR-16` | Referring provider, by NPI | `ServiceRequest.requester` |
| `TQ1-8` | Date to be seen by: two weeks before the planned start of radiation | `ServiceRequest.occurrencePeriod.end` |
| `OBR-4` | LOINC `57133-1`, Referral note. 360X uses it in every request | |
| `OBR-31` | What is asked, as text | `ServiceRequest.code.text` and `note` |

Organization and patient number authorities under `2.999` are examples.

## What changed on 2026-12-23

The earlier version followed our own mapping notes. The IHE 360X specification (Rev. 1.2) says otherwise:

| Was | Now |
|---|---|
| Allergy (`AL1`) and diagnosis (`DG1`) in the order | Removed. They belong in the clinical document |
| Service coded `99242` | `57133-1`, with the request as text in `OBR-31` |
| "A request has no clinical document" | A request must have one |
| "Insurance never travels in v2" | It may, in `IN1`. This sample still has none |
| Short organization names, local time | Organization identifiers, UTC |
| `MSH-15` = `AL`, `MSH-21` empty | `NE`, `360X` |
| Requested dentist and deadline in `NTE` | Deadline in `TQ1-8` and `OBR-31`. 360X has no field for a named receiving dentist |

## What changed on 2026-12-25

`OBR-31` follows the new use case: diagnosis and stage, radiation plan, planned start, and the health plan's requirement. The request for the dose at tooth #30 is gone. The dentist asks for it after the examination.

Not run: this message through any system outside this repository.
