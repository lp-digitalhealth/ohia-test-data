# UC08-I5: Clinical Information Request

**Corresponds to:** 2027-02-04, 10:00 through 2027-02-05, 14:00.

**Setting:** Northside Health Center ↔ The Kidney and Hypertension Center

## What happens

At 10:00 on February 4 Dr. Okafor examines Angela (`D0150`) and takes a full-mouth series and a panoramic radiograph (`D0210`, `D0330`). Findings:

- Generalized periodontitis, stage II, grade B. Probing depths 4–5 mm, generalized bleeding, horizontal bone loss
- Tooth #19: periapical abscess, non-restorable
- Tooth #3: retained roots
- 28 teeth present; third molars previously removed

At 11:15 he asks Dr. Voss's office for her dialysis schedule, recent labs, and guidance on blood thinners.

The office answers at 14:00 the next day.

| Lab | Result | Collected |
|---|---|---|
| Hemoglobin | 10.8 g/dL | 2027-02-03 |
| Platelets | 182 ×10³/µL | 2027-02-03 |
| INR | 1.0 | 2027-02-03 |
| Potassium | 4.9 mmol/L | 2027-02-03 |
| Hemoglobin A1c | 7.4% | 2027-01-13 |

Guidance:

- Dialysis Monday, Wednesday and Friday mornings. Invasive care on other days
- Heparin at dialysis only
- Continue aspirin. Hold clopidogrel five days before the extractions ⚠️
- Avoid NSAIDs. Dose antibiotics and analgesics for ESRD

Dr. Okafor schedules the extractions for Thursday, February 11. Angela stops clopidogrel on February 6.

## What Angela Sees (patient-facing)

Nothing.

## Key resources exchanged in this interaction

| Resource | Content |
|---|---|
| `Encounter`, `Procedure` (three) | Evaluation and radiographs |
| `Condition` (three), `Observation` (two) | Dental findings, as text |
| `Task` (CDex data request) | `requested`; then `completed`, with the answer as output |
| `Observation` (five) | Labs, with LOINC codes |
| `DocumentReference` | Dialysis schedule and medication guidance |
| `Provenance` | Author Dr. Voss |

## Why this matters for testing

1. Northside sends a data request to Dr. Voss's office and links it to the referral.
2. Labs return as data, each with a LOINC code.
3. Dr. Okafor sees the clopidogrel guidance before he schedules the extractions.

## What's deliberately NOT part of this interaction

- Radiograph images.
- Medication lists (Interactions 3 and 4).
- Treatment (Interaction 6).

## To confirm

- The five-day clopidogrel hold, and who advises it (pending nephrologist interviews).
- Antibiotic prophylaxis. The guidance in the FHIR file does not mention it.
