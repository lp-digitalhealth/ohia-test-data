# UC05-I3: One Device, Two Codes

**Corresponds to:** 2026-03-23, 08:30 (order to the lab) through 2026-05-18, 10:30 (last adjustment).

**Setting:** First Coast Dental Sleep Center → SunCoast Oral Appliance Lab, and → billing

## What happens

### Making and delivering the appliance

With the approval in hand, Dr. Mercer sends the scans to the lab on March 23. The lab order points to the approval, so anyone can see the work was authorized before it began. The appliance is finished on April 1.

On April 6 Maya receives it. Dr. Mercer checks the fit. The device is recorded with its lot and serial number, so it can be traced if there is ever a problem with it.

### Finding the right position

The appliance works by holding the jaw forward, and the right distance differs per person. Dr. Mercer adjusts it at three visits:

| Visit | Jaw position after the visit |
|---|---:|
| April 20 | 4.0 mm |
| May 4 | 5.5 mm |
| May 18 | 6.5 mm |

### Billing it

This is the part that is hard in real life. A dentist made and delivered a dental device, and a **medical** plan pays for it.

- In the dental record, the appliance is `D9947` and each adjustment is `D9948`.
- On the claim there is **one line: `E0486`**, medical equipment.

The practice first prepares a **claims-sharing package**: who, what, when, why and the authorization number, with both codes on the one line and **no amounts**. Any billing system can turn it into the claim a payer needs. **That package is what this interaction tests.**

What happens next is included as optional data: the medical claim for $1,850.00, the plan's decision, the payment of $1,120.00 to the practice and $280.00 left for Maya.

## What Maya Sees (patient-facing)

**No notification about the referral.** Its status does not change here. Maya knows she has the appliance: she was there.

If her app also reads the plan's records, the paid claim appears after April 21. It comes from the plan, not from the referral.

## Key resources exchanged in this interaction

| Resource | What it carries |
|---|---|
| `ServiceRequest`, `Task` (lab) | The fabrication order and its completion |
| `Device`, `SupplyDelivery` | The appliance and its delivery |
| `Procedure` | One placement, three adjustments |
| `ExplanationOfBenefit` (claims sharing) | **The tested package.** No amounts |
| `Claim`, `ClaimResponse`, `ExplanationOfBenefit` (medical) | Optional: the claim and its payment |

## Why this matters for testing

- **One device must be paid once.** `D9947` and `E0486` are the same appliance. A system that turns each code into a claim line bills twice.
- **Adjustments are care, not extra charges.** The three `D9948` records stay in the chart.
- **The authorization number must arrive.** It is in the approval, the package and the claim. If it gets lost, the claim is denied although the work was approved.
- **The diagnosis on a dentist's claim is not the dentist's.** `G47.33` comes from the physician.

## What's deliberately NOT part of this interaction

- A dental claim, or an X12 file of any kind.
- Real prices. All amounts are invented.
- Completing the dental work or closing the referral. The appliance is delivered, but it still has to be adjusted, and nobody knows yet whether it works.
