# UC05-I1: The Mask Didn't Work

**Corresponds to:** 2026-03-13, 09:00 (follow-up visit) through 09:31 (referral sent).

**Setting:** River City Sleep Medicine → First Coast Dental Sleep Center

## What happens

Dr. Nanduri already knows what is wrong. A home sleep test in February showed moderate sleep apnea: 22.6 breathing events an hour, with oxygen falling to 83%. She prescribed a PAP machine.

Today Maya is back, and it is not working. The mask makes her feel shut in, leaks air and irritates her face. The machine's record says the same in numbers: used on 9 of 21 nights, for more than four hours on only 3. Dr. Nanduri records that Maya cannot tolerate PAP. They talk through the options, and Maya prefers an oral appliance.

Two things follow:

1. **The order, and the plan's answer.** Dr. Nanduri orders a custom oral appliance (`E0486`). As she signs, her system asks the plan what it requires. The plan answers: prior authorization, under the medical equipment benefit, with a list of documents. One of them she cannot provide: a dental assessment.

2. **The referral.** At 09:30 the referral goes to Dr. Mercer at First Coast Dental Sleep Center. It asks him two things: is Maya a suitable candidate, and if so, provide the treatment. The sleep test, the PAP record, the order and the coverage go with it.

The referral also says what it does **not** ask: Dr. Mercer is not asked to diagnose sleep apnea. That is done.

## What Maya Sees (patient-facing)

📱 **Notification:** *"Referral sent to First Coast Dental Sleep Center."*

She does not see the exchange with the plan. That is between the practice and the payer.

## Key resources exchanged in this interaction

| Resource | What it carries |
|---|---|
| `ServiceRequest` (referral) | What is asked, of whom, and why |
| `Task` | Where the referral stands: `requested`, `referral-sent` |
| `ServiceRequest` (order) | The appliance, `E0486` |
| `Condition` | Sleep apnea, `G47.33`, diagnosed by the physician |
| `DiagnosticReport`, `Observation` | The sleep test: REI, lowest oxygen; the Epworth score |
| `Observation`, `DocumentReference` | PAP: nights used, why it failed, the machine's report |
| `Coverage` | Named in the referral, so the dentist knows who pays |

## Why this matters for testing

- **The question reaches the plan at the right moment.** If the requirement for a dental assessment appears only after the referral has gone, the referral asks for the wrong thing.
- **The evidence travels with the referral.** The dentist will need the sleep test and the PAP record for the authorization in interaction 2. If they are missing here, someone picks up a phone.
- **Order and referral are two records.** One says "make this device". The other says "assess and treat this patient". A system that merges them loses one.

## What's deliberately NOT part of this interaction

- The referral from primary care (February 3), the sleep test and the PAP trial. They are loaded as background.
- Booking the dental appointment. There is no test file for it.
- Any claim that the dentist made a diagnosis.
