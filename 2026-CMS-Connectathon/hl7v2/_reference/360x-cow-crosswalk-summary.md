# 360X and FHIR: which message means what

360X column: IHE 360X, Rev. 1.2. FHIR columns: [the crosswalk in `ode-360x-adapter`](https://github.com/lp-digitalhealth/ode-360x-adapter/blob/main/spec/mapping/360x-cow-crosswalk.md).

**The crosswalk still has older 360X message types in places (seen 2026-12-23).** Where it differs from this page on the 360X side, follow the specification.

| 360X step | v2 message | `ORC-1` / `ORC-5` | Clinical document | `Task.status` | `Task.businessStatus` |
|---|---|---|---|---|---|
| Request | `OMG^O19` | `NW` | Required | requested | received |
| Accept | `OSU^O51` | `OK` / `IP` | | accepted | accepted |
| Decline | `OSU^O51` | `UA` / `CA` | | rejected | declined |
| Interim note | `OSU^O51` | `SC` / `A` | Required | in-progress | interim-results |
| Outcome | `OSU^O51` | `SC` / `CM` | Required | completed | outcome-final |
| Cancellation asked for | `OSU^O51` | `CA` / `CA` | | | |
| Cancellation confirmed | `OSU^O51` | `CR` / `CA` | | cancelled | cancelled |
| Appointment booked | `SIU^S12` | | | in-progress | appointment-booked |
| Appointment moved or cancelled | `SIU^S13`, `SIU^S15` | | | | |
| No-show | `SIU^S26` | | | in-progress | appointment-noshow |

- **Referral id:** `ORC-2` with its assigning authority (`SCH-26` in appointment messages). In FHIR: `ServiceRequest.identifier` and `Task.identifier`.
- **Problems, medications and allergies** are in the clinical document, not in the v2 message.
- **Insurance** may be in the order (`IN1`) and in the clinical document.
- **A named receiving dentist** has no field in the request.

Examples of every row: [`360x/`](../../360x/README.md).
