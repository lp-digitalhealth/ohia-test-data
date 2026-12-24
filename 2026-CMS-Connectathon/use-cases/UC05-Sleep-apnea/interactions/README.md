# UC05 Interaction-Level Materials

The [use case](../UC05-Medical-to-Dental-Sleep-Apnea.md) tells Maya's whole story. These files break it into the four parts that can be tested. Each says what happens, what Maya sees, and what a tester learns from it. To load the data for one part only, use the [companion guide](../../../companion-guides/UC05-companion-guide.md).

| Interaction | Dates | Who exchanges | FHIR files |
|---|---|---|---|
| [UC05-I1: The Mask Didn't Work](uc05-i1-the-mask-didnt-work.md) | 2026-03-13 | Sleep medicine → dental practice; sleep medicine ↔ payer | built |
| [UC05-I2: Two Offices, One Request](uc05-i2-two-offices-one-request.md) | 2026-03-16 to 03-20 | Dental practice → sleep medicine (accepts); dental practice ↔ payer | built |
| [UC05-I3: One Device, Two Codes](uc05-i3-one-device-two-codes.md) | 2026-03-23 to 05-18 | Dental practice → lab; dental practice → billing | built |
| [UC05-I4: Did It Work?](uc05-i4-did-it-work.md) | 2026-05-18 to 05-25 | Dental practice ↔ sleep medicine | built |

**Encounters are not interactions.** The story has six visits; the testing has four exchanges. The visit to primary care, the first sleep test and the PAP trial come before interaction 1. They are included as background data and are not tested.

**What changed (2026-12-24):** earlier files here counted the primary care referral as interaction 1. The test data never did. The files now follow the data.
