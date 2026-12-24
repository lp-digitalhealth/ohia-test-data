# UC05-I3: Appliance Delivery, Titration and Billing

**Corresponds to:** 2026-03-23, 08:30 through 2026-05-18, 10:30.

**Setting:** First Coast Dental Sleep Center → SunCoast Oral Appliance Lab; First Coast Dental Sleep Center → billing

## What happens

On March 23 Dr. Mercer sends the scans and fabrication order to SunCoast. The appliance is completed April 1.

On April 6 Dr. Mercer delivers the appliance and confirms initial fit (`D9947`). The lot and serial numbers are recorded.

Titration (`D9948`):

| Visit | Protrusive setting |
|---|---:|
| April 20 | 4.0 mm |
| May 4 | 5.5 mm |
| May 18 | 6.5 mm |

On April 7 the practice prepares the claims-sharing package: one line with `E0486` and `D9947`, `G47.33`, and the authorization number, without amounts. The appliance is billed to the medical plan as `E0486`. `D9947` and `D9948` remain in the dental record and are not billed separately.

The medical claim, adjudication and payment are included as optional data.

## What Maya Sees (patient-facing)

No referral notification. The paid claim is available through the payer's Patient Access API after April 21.

## Key resources exchanged in this interaction

| Resource | Content |
|---|---|
| `ServiceRequest`, `Task` (lab) | Fabrication order and completion |
| `Device`, `SupplyDelivery` | Appliance, lot and serial number, delivery |
| `Procedure` | Placement and three titrations |
| `ExplanationOfBenefit` (claims sharing) | Claims-sharing package. **This is what is tested** |
| `Claim`, `ClaimResponse`, `ExplanationOfBenefit` (medical) | Optional |

## Why this matters for testing

1. The lab order follows the approval and references it.
2. `E0486` and `D9947` describe one appliance and produce one claim line.
3. The authorization number carries from the approval to the package and the claim.

## What's deliberately NOT part of this interaction

- Dental claim and X12 files.
- Real prices. All amounts are synthetic.
- Follow-up sleep study (Interaction 4).
