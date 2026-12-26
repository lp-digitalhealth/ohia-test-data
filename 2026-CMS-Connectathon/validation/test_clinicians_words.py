"""The clinicians' own descriptions stay in the use cases. A code or a shorter text never replaces them."""
import re
import unittest
from pathlib import Path

CASES = Path(__file__).resolve().parent.parent / "use-cases"
UC02 = "UC02-tooth-extraction/UC02-tooth-extraction.md"
UC03 = "UC03-pediatric-referral/UC03-Pediatric-Referral.md"
UC03_I = "UC03-pediatric-referral/interactions/"
UC04 = "UC04-teledentistry-referral/UC04-Teledentistry-Referral.md"
UC04_I1 = "UC04-teledentistry-referral/interactions/uc04a-i1-tuesday-night-pain.md"
UC05 = "UC05-Sleep-apnea/UC05-Medical-to-Dental-Sleep-Apnea.md"
UC05_I4 = "UC05-Sleep-apnea/interactions/uc05-i4-follow-up-sleep-study-and-referral-closure.md"
UC07 = "UC07-Texas-Medicaid-Pediatric-RootCanal/UC07-Texas-Medicaid-Pediatric-RootCanal.md"
UC08 = ("UC08-kidney-oral-evaluation/UC08A-Kidney-Transplant-Oral-Evaluation.md",
        "UC08-kidney-oral-evaluation/UC08B-Kidney-Transplant-Oral-Evaluation-original-medicare.md")
UC08_I = "UC08-kidney-oral-evaluation/interactions/"
UC08_PERIO = "Probing depths 4–5 mm, generalized bleeding on probing, radiographic horizontal bone loss, heavy calculus"
UC08_HEALED = ("No swelling, drainage, or symptomatic tooth", "Bleeding on probing is markedly reduced",
               "No active oral infection identified on clinical and radiographic examination")
OLDER = "UC-Pediatric-RootCanal-Restorative.md"
TEACHING = ("proper brushing technique, floss instruction, and age-appropriate toothpaste guidance",
            "sent home with a toothbrush, toothpaste, and floss")

AGGRESSIVE = ("Aggressive, not chronic: chronic periodontitis is a slow adult disease, whereas the rapid breakdown seen here in a "
              "child with poorly controlled Type 1 diabetes is the aggressive pattern.")
PA_CARIES = "| **Diagnosis** | Dental caries on pit and fissure surface penetrating into the pulp; periapical abscess without sinus |"
EXAM = ("Timothy has lost two teeth (both lower central incisors): one site remains edentulous; one adult tooth is "
        "partially erupted",
        "pain around the area of the missing teeth",
        "A significant amount of gingivitis is present on examination",
        "acute gingivitis, plaque-induced",
        "household includes tobacco smoke exposure",
        "a risk substantially elevated by Timothy's poorly controlled Type 1 diabetes, which impairs immune response "
        "and periodontal tissue healing")
PLAQUE = "to remove supragingival and subgingival plaque and calculus"
BOTH_WAYS = "exacerbates glycemic dysregulation, and poor glycemic control accelerates periodontal disease progression"
DIAGNOSIS = ("early-stage periodontitis (aggressive periodontitis, localized, slight), consistent with the accelerated "
             "periodontal disease trajectory associated with poorly controlled Type 1 diabetes")
HEALING = "improved glycemic control supports periodontal healing"

WORDS = {
    UC02: ("| **Diagnosis** | Periapical abscess without sinus; non-restorable tooth — vertical root fracture |",
           "includes the diagnosis in the dentist's words",
           "and dental diagnosis in the dentist's words, in a format",
           "Periapical abscess without sinus: presenting diagnosis; confirmed intraoperatively",
           "- Non-restorable tooth — vertical root fracture below CEJ",
           "- Non-restorable — vertical root fracture confirmed"),
    UC03: EXAM + TEACHING + (
           AGGRESSIVE, PLAQUE, BOTH_WAYS, HEALING, DIAGNOSIS,
           "Given Timothy's age and dental development, this is a clinically significant finding.",
           "bidirectionally linked — coordination with endocrinologist recommended",
           "recommend HbA1c review and diabetes management reassessment",
           "Coordinate recall with dental provider at six months",
           "poorly controlled at time of referral, presenting with acute gingivitis",
           "Diabetes significantly elevates risk of rapid periodontitis progression.",
           "limited caregiver medical history knowledge reinforces need for pre-encounter record delivery",
           "Mixed dentition — primary and partially erupted permanent teeth present",
           "Six-month dental recall with periodontal reassessment",
           "may complicate insulin management"),
    UC03_I + "uc03-i1-checkup-finds-something-else.md": EXAM,
    UC03_I + "uc03-i3-three-months-later.md": TEACHING + (AGGRESSIVE, PLAQUE, "E" + DIAGNOSIS[1:], "Unusual to see in a seven-year-old."),
    UC03_I + "uc03-i4-telling-both-doctors.md": (BOTH_WAYS, HEALING, "Periodontitis may also complicate insulin management"),
    UC04: ("Clinical presentation consistent with suspected irreversible pulpitis, tooth #9.",
           "Irreversible pulpitis: presenting diagnosis (virtual); confirmed (in-office)\n",
           "Periapical abscess without sinus: confirmed in-office (radiographic)",
           "confirmed (in-office); resolved by extraction",
           "Secondary caries tooth #3; moderate caries teeth #4 and #12"),
    UC04_I1: ("is consistent with suspected irreversible pulpitis in tooth #9",),
    UC05: ("The dentist does not diagnose OSA. The dentist determines whether Maya is a safe oral-appliance candidate.",
           "Patient is dentally appropriate for a custom titratable mandibular advancement device. No active periodontal "
           "infection. No unstable dentition. No TMJ contraindication. Adequate protrusive range for titration.",
           "an unattended home sleep apnea test",
           "TMJ history, mandibular range of motion, missing teeth, and ability to retain a mandibular advancement device",
           "improved sleep and reduced daytime sleepiness"),
    UC05_I4: ("improved sleep and reduced daytime sleepiness",),
    UC07: ("- MOB decay extending to the pulp, tooth #4", "periapical infection, tooth #4", PA_CARIES, "with CDT codes, tooth number, and diagnoses in words"),
    OLDER: ("Presenting diagnosis — decay to pulp, tooth #4", "periapical infection associated with tooth #4",
            "| **Diagnosis** | Caries penetrating into pulp; periapical abscess without sinus |", "includes the diagnosis in the dentist's words"),
} | {case: ("| Periodontitis | Generalized, Stage II, Grade B. " + UC08_PERIO + " |",
            "| Tooth #19 | Periapical abscess: periapical radiolucency with localized swelling; gross caries; non-restorable |",
            "| Tooth #3 | Retained roots; periapical radiolucency |",
            "| Other | Dry mouth reported |",
            "| Calcium channel blockers are associated with gingival enlargement |",
            "| Confirm meal and insulin taken before morning visits |",
            "preferably the day after a session", "on dialysis days, give after the session",
            "Left arm: no blood pressure cuff, no venous access",
            "third molars (#1, #16, #17, #32) previously removed", "| Phosphate binder |", "| Secondary hyperparathyroidism |",
            "in-center hemodialysis", "| Heparin, unfractionated |", "Platelet count and INR are within normal limits",
            "teeth 2, 4–8 |", "teeth 25–31 |", "teeth 9–15 |", "teeth 18, 20–24 |",
            "to allow tissue response before assessing",
            "No intraoperative or post-operative complications") + UC08_HEALED + (
            "Extraction sites healed. No active oral infection.",) for case in UC08} | {
    UC08_I + "uc08-i5-clinical-information-request.md": (
        UC08_PERIO, "with periapical radiolucency and localized swelling; gross caries; non-restorable",
        "retained roots; periapical radiolucency", "Dry mouth reported",
        "Invasive care on other days, preferably the day after a session", "Left arm: no blood pressure cuff, no venous access",
        "for ESRD; on dialysis days, give after the session"),
    UC08_I + "uc08-i6-oral-evaluation-report.md": UC08_HEALED + ("No intraoperative or post-operative complications",)}


# Said once in each half of UC02 (UC02a and UC02b).
TWICE = "Periapical abscess without sinus: presenting diagnosis; confirmed intraoperatively"


class CliniciansWords(unittest.TestCase):
    def test_both_halves_of_uc02_have_the_findings(self):
        self.assertEqual(2, (CASES / UC02).read_text(encoding="utf-8").count(TWICE))

    def test_uc08_dentist_has_words_and_the_medical_conditions_have_codes(self):
        for case in UC08:
            with self.subTest(file=case):
                text = (CASES / case).read_text(encoding="utf-8")
                self.assertEqual([], re.findall(r"\bK\d\d\.?\d*\b", text))
                for code in ("N18.6", "Z99.2", "E11.22", "I12.0", "Z79.4"):
                    self.assertIn(f"| `{code}` |", text)
                self.assertIn("end-stage renal disease (`ICD-10: N18.6`)", text)
                self.assertIn("| Reason codes | `Z01.818`, `N18.6`, `Z99.2` |", text)

    def test_a_physician_keeps_the_icd_code(self):
        text = (CASES / UC03).read_text(encoding="utf-8")
        for words in ("Dr. Smith documents acute gingivitis, plaque-induced (`K05.00`)",
                      "| Gingivitis, acute, plaque-induced, 2026-05-14 | `K05.00`",
                      "| Reason codes | `K05.00`, `E10.9` |",
                      "Type 1 diabetes (E10.9)"):
            with self.subTest(words=words):
                self.assertIn(words, text)

    def test_the_original_words_are_there(self):
        for name, phrases in WORDS.items():
            text = (CASES / name).read_text(encoding="utf-8")
            for phrase in phrases:
                with self.subTest(file=name, words=phrase):
                    self.assertTrue(phrase in text, "the clinician's words are missing")


if __name__ == "__main__":
    unittest.main()
