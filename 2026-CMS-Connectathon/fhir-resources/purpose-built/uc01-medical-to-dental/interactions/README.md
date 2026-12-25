# UC01 FHIR Resources by Interaction

File lists, load order and expected results: [companion guide](../../../../companion-guides/UC01-companion-guide.md).

| Folder | Content | Bundle |
|---|---|---:|
| [`interaction-01/`](interaction-01/) | IMRT order, open questionnaire, referral, `Task` (`requested`, `accepted`), medicines, allergy | 50 |
| [`interaction-02/`](interaction-02/) | Oral evaluation, dental findings, radiograph reports, dose request, dose | 57 |
| [`interaction-03/`](interaction-03/) | Extractions, healing check, oral evaluation report, `Task` (`in-progress`, `completed`), closed referral | 66 |
| [`interaction-04/`](interaction-04/) | Completed questionnaire, prior authorization request and approval, decision for the app | 70 |

- Each bundle holds the durable and base records and every interaction up to that point. [`interaction-02-delta-bundle.json`](interaction-02/interaction-02-delta-bundle.json) holds the eight records of Interaction 2 only.
- John's conditions, stage, pathology, imaging and tumor board note are in [`../base/`](../base/). They are in his record before the use case starts.
- Encounters 1, 2, 3 and 5 of the use case have files. The planning CT (4) and the start of radiation (6) do not.

## Who sends which copy of the referral

| Sender | What it sends |
|---|---|
| Cancer center | The `ServiceRequest` (`active`) with the `Task` |
| Dental practice | Updates to the `Task`, and its results. The Interaction 3 bundle carries the referral unchanged (`active`) |
| Cancer center | Its own referral as `completed` ([`servicerequest-dental-referral-completed.json`](interaction-03/servicerequest-dental-referral-completed.json); in the Interaction 4 bundle) |

## Modeling choices

- **One `Task`.** It covers the referral and IBX's open dental item. The files are versions of one resource.
- **Dose request.** A note on the `Task`. The receiving practice does not change the `ServiceRequest`.
- **Dose.** `preliminary`, because it is an estimate before the planning CT. The code is text: no LOINC code exists.
- **Oral evaluation report.** A `DiagnosticReport` in Interaction 3. The same text goes to IBX as a `DocumentReference` in Interaction 4, because the PAS profile takes documents, not this report.
- **Dates in June 2026** have no day, as in the use case.
