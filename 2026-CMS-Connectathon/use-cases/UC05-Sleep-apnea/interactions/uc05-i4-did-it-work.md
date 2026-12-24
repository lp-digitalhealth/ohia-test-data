# UC05-I4: Did It Work?

**Corresponds to:** 2026-05-18, 11:00 (dentist's update) through 2026-05-25, 09:11 (referral closed).

**Setting:** First Coast Dental Sleep Center → River City Sleep Medicine

## What happens

### The dentist reports, May 18

After the third adjustment Maya says she sleeps better and is less sleepy during the day. The position is stable at 6.5 mm. Dr. Mercer sends Dr. Nanduri an update with that, and one conclusion: Maya is **ready to be tested again**.

He does not say that her sleep apnea is under control. He cannot know that. Feeling better is a good sign, not a measurement.

### The physician measures, May 19 to 25

Dr. Nanduri orders a second home sleep test, this time with the appliance in place.

| | February | May |
|---|---|---|
| Breathing events per hour | 22.6 | **7.8** |
| Lowest oxygen saturation | 83% | **90%** |

That is about 65% fewer events. **The treatment works. It is not a cure:** mild sleep apnea remains. Dr. Nanduri records her conclusion, keeps Maya on the appliance and plans a yearly check.

At 09:10 on May 25 the referral that she sent in March is completed. Her own copy of the referral is marked completed too.

## What Maya Sees (patient-facing)

📱 **Notification:** *"Your oral appliance referral is complete."*

She gets **nothing** when the dentist's update reaches the physician on May 18. That is one clinician writing to another.

## Key resources exchanged in this interaction

| Resource | What it carries |
|---|---|
| `Communication` | The dentist's update to the physician |
| `DiagnosticReport` + three `Observation`s | Better sleep, less sleepiness, final position |
| `ServiceRequest`, `Procedure`, `DiagnosticReport` | The second sleep test |
| `ClinicalImpression` | The physician's conclusion: effective |
| `Task` | `completed`, `outcome-final`, with links to all results |
| `ServiceRequest` (referral) | The physician's own copy, `completed`. A separate file, in no bundle |

## Why this matters for testing

- **Closed means "we know the outcome".** The referral stays open for seven weeks after delivery. A system that closes it when the device is delivered misses the point of the referral.
- **Before and after must be comparable.** Same test, same measure, same unit. A system should be able to put 22.6 beside 7.8.
- **Two judgments, two professions.** The dentist says the appliance is stable. The physician says the apnea is better. They should not be merged.
- **Only the referrer changes the referral.** The dental practice reports through the `Task` and never edits the physician's `ServiceRequest`.

## What's deliberately NOT part of this interaction

- The yearly check. It is planned, and there is no file for it.
- A new authorization or claim.
