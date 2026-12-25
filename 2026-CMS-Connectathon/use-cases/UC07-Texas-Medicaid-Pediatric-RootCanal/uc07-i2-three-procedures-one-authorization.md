# UC07-I2: Three Procedures, One Authorization

**Corresponds to:** 2026-07-09, 08:00 (CRD) through 2026-07-15, 15:00 (approval received and appointment set).

## What happens

The next business morning, Dr. Garcia's staff enter the treatment plan: root canal therapy (D3320), a build-up (D2950), and a crown (D2740), all on tooth #4. The moment the order is entered, his EHR asks DentaQuest what it needs, and DentaQuest answers within minutes: **prior authorization is required**.

Before anyone fills in a form, the practice's prior-authorization coordinator asks DentaQuest what it already holds on Joe. Dr. Garcia has never seen him, and the practice's chart is one day old. The practice is entitled to ask because Joe went onto its **attribution list** at DentaQuest on July 8, the day the plan received the referral notice. DentaQuest's **Provider Access API** answers with Joe's coverage and his claims history, without any dollar amounts: two routine visits at Dr. Parker's practice, on 2025-07-15 (exam, cleaning, four bitewings, fluoride varnish) and 2026-01-20 (exam, cleaning, fluoride varnish). There is no earlier prior authorization. Nothing in the history is on tooth #4, and none of the three requested procedures has been done before, so the coordinator knows the request will not collide with an earlier root canal or crown. The July 8 visit is not there yet: Dr. Parker's practice does not bill it until Interaction 5.

The EHR then retrieves DentaQuest's documentation requirements and pre-fills what it can from the chart: the diagnosis, the tooth, the radiographic findings. DentaQuest's answer is that **clinical notes documenting medical necessity and images are required**.

On July 10, Dr. Garcia's office submits the request electronically. Rather than stuffing notes and radiographs into the authorization transaction as inline base64, the practice publishes them as an **ARex manifest**: a signed list of individually retrievable objects with a digest for each. The authorization `Claim` points to that manifest. At 09:05, DentaQuest retrieves the objects and verifies each digest.

DentaQuest reviews and approves on **July 15**. That is three business days after submission, in line with DentaQuest's published standard turnaround for Texas. The response carries an authorization number and a validity window of 180 days. Dr. Garcia's office then books Joe for the following week.

## Why this matters for testing

This is the highest-novelty interaction in UC07. It exercises Da Vinci CRD, DTR, and PAS against a dental benefit and CDT codes, and then adds two things UC02a did not have:

- **Provider Access before the request.** The receiving practice reads the plan's own record of a patient it has never treated. Three things are tested: the practice reaches the member only through its attribution list; the claims come back on the **non-financial** profile (the federal rule excludes remittances and cost-sharing from what providers receive); and the practice can match the plan's member, practices and dentists to its own by business identifiers. The two earlier visits are **invented history**, added so there is something to read; they are not part of Joe's clinical story.
- **A bundled, multi-procedure request.** Root canal, build-up, and crown are submitted and decided as one coordinated authorization with three service lines, not three independent requests. The test is whether the plan's rules engine and the PAS `Claim` / `ClaimResponse` handle that bundle with consistent per-line outcomes.
- **Out-of-band attachments via ARex.** Supporting evidence is delivered by reference, with signed-manifest and per-object digest verification. ARex is a draft. ARex has been accepted by FAST, HL7's FHIR at Scale Taskforce, to become an HL7 specification, and OHIA adopts it on that assumption. Failure modes worth exercising include a digest mismatch, an expired grant, and a manifest the payer cannot retrieve.

The authorization number returned here has to survive intact to the restorative practice's claim in Interaction 5.

## What's deliberately NOT part of this interaction

The consultation and consent. Joe hasn't been seen by Dr. Garcia yet. That happens in Interaction 3.

The standard's bulk export (`Group/[id]/$davinci-data-export`). For this event the test server serves the same Provider Access resources by ordinary read and search; the asynchronous export comes later.
