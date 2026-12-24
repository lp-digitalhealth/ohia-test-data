# UC05-I2: Two Offices, One Request

**Corresponds to:** 2026-03-16, 10:00 (referral accepted) through 2026-03-20, 09:14 (approval received).

**Setting:** First Coast Dental Sleep Center ↔ Florida Blue HMO (test payer)

## What happens

### The dental practice accepts, March 16

First Coast Dental Sleep Center accepts the referral, and Dr. Mercer takes responsibility for it. The sleep practice can see that somebody is now looking after Maya. The date was chosen for testing.

### The assessment, March 18

Dr. Mercer sees Maya with the sleep physician's records already in front of him. He does not repeat that work. His question is whether her mouth and jaw can support a device that holds the lower jaw forward every night.

He checks for gum infection, loose teeth, jaw joint problems, missing teeth and how far the jaw moves. He takes a panoramic radiograph and scans both arches and the bite. Everything is favorable. He signs a readiness assessment: Maya is a suitable candidate, and work can begin **once the plan approves**.

### The request, March 19

The practice opens the plan's form. It has 18 questions, and **neither office could answer them all alone**. The diagnosis, sleep test, PAP history and order come from Dr. Nanduri. The state of the teeth, gums and jaw comes from Dr. Mercer. So does the treatment plan.

At 10:20 the practice sends the request for one custom appliance (`E0486`), with the evidence from both offices attached by reference.

### The answer, March 20

At 09:12 the plan approves. The answer carries an authorization number, `AUTH-UC05-E0486-260320`, valid until June 30. Everything that follows depends on that number: the lab order, the claim and the payment.

## What Maya Sees (patient-facing)

📱 **Notification:** *"Oral appliance approved — ready for fabrication."*

She gets one message, for the decision. She does not see the acceptance, the form, the request or the plan's internal notes.

## Key resources exchanged in this interaction

| Resource | What it carries |
|---|---|
| `DiagnosticReport` + eight `Observation`s | The readiness assessment and each finding behind it |
| `ImagingStudy`, `DocumentReference` | The radiograph and the scans, by link. No image is inside the file |
| `QuestionnaireResponse` | The 18 answers |
| `Claim` (`use: preauthorization`) | The request, with links to all evidence |
| `ClaimResponse` | The approval and its number |
| `Task` | First `accepted`, with Dr. Mercer as owner. Then `in-progress`, `pa-approved`. It is the same `Task` as in interaction 1 |

## Why this matters for testing

- **Evidence from two professions in one request.** Can the plan's system tell that one practitioner ordered the device and another will provide and bill it?
- **Findings as data, not as a letter.** "No active periodontal infection" is a separate, readable fact. A payer's system can check it without a person opening a PDF.
- **A "no" that is good news.** Three findings are recorded as `false`: no infection, no unstable teeth, no jaw joint contraindication. A system that drops `false` values, or shows them as problems, gets this patient wrong.

## What's deliberately NOT part of this interaction

- A request for dental benefits. The plan covers this as medical equipment.
- Any work by the lab. Nothing is made before approval.
- Moving the image and scan files themselves. The links are invented and lead nowhere.
