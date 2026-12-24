# UC05-I4: Did It Work?

**Corresponds to:** 2026-05-18, 11:00 (dentist's update) through 2026-05-25, 09:11 (referral closed).

**Setting:** First Coast Dental Sleep Center → River City Sleep Medicine

## What happens

### The dentist reports, May 18

After the third adjustment Maya says she sleeps better and is less sleepy during the day. The position is stable at 6.5 mm. Dr. Mercer sends Dr. Nanduri an update with that, and one conclusion: Maya is **ready to be tested again**.

**The dental work is now finished.** The dental practice marks its `Task` as completed and attaches the update. The referral itself stays open.

He does not say that her sleep apnea is under control. He cannot know that. Feeling better is a good sign, not a measurement.

### The physician measures, May 19 to 25

Dr. Nanduri orders a second home sleep test, this time with the appliance in place.

| | February | May |
|---|---|---|
| Breathing events per hour | 22.6 | **7.8** |
| Lowest oxygen saturation | 83% | **90%** |

That is about 65% fewer events. **The treatment works. It is not a cure:** mild sleep apnea remains. Dr. Nanduri records that conclusion, keeps Maya on the appliance and plans a yearly check.

Only now, on May 25, does Dr. Nanduri close the referral that went out in March. The request belongs to the physician, so nobody else may close it.

## What Maya Sees (patient-facing)

📱 **May 18:** *"Your dental treatment is complete. Your sleep doctor will check the results."*

📱 **May 25:** *"Your oral appliance referral is complete."*

The two messages have different causes. The first comes from the dental practice's `Task`, the second from the physician's `ServiceRequest`. She does **not** see the dentist's letter to the physician. That is one clinician writing to another.

## Key resources exchanged in this interaction

| Resource | What it carries |
|---|---|
| `Communication` | The dentist's update to the physician |
| `DiagnosticReport` + three `Observation`s | Better sleep, less sleepiness, final position |
| `ServiceRequest`, `Procedure`, `DiagnosticReport` | The second sleep test |
| `ClinicalImpression` | The physician's conclusion: effective |
| `Task` | `completed`, `outcome-final` on May 18, with links to what the **dental practice** returned. The second sleep test is not in it |
| `ServiceRequest` (referral) | Set to `completed` by the physician on May 25. A separate file, in no bundle |

## Why this matters for testing

- **"The dentist is done" is not "the referral is done".** For a week the `Task` is completed and the referral is still active. A system that closes the referral by itself when the `Task` completes gets this wrong.
- **Before and after must be comparable.** Same test, same measure, same unit. A system should be able to put 22.6 beside 7.8.
- **Two judgments, two professions.** The dentist says the appliance is stable. The physician says the apnea is better. They should not be merged.
- **Only the referrer changes the referral.** The dental practice reports through the `Task` and never edits the physician's `ServiceRequest`.

## What's deliberately NOT part of this interaction

- The yearly check. It is planned, and there is no file for it.
- A new authorization or claim.
