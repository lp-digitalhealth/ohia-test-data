"""Dental claims are CDT only: no diagnosis and no ICD code on a claim, prior authorization or EOB for a dental plan, nor in its forms or notes."""
import base64
import json
import re
import unittest
import validate as v

MEDICAL_PLANS = {"Organization/org-ibx", "Organization/org-florida-blue-hmo", "Organization/org-humana"}     # every other payer is a dental plan
MEDICAL_FORMS = ("questionnaire-ibx-imrt-pa-dtr", "florida-blue-e0486-pa-dtr")
MEDICAL_RULES = {"plandef-ibx-imrt-pa-rule", "lib-ibx-imrt-pa-logic", "plandef-florida-blue-e0486-pa-rule", "lib-florida-blue-e0486-pa-logic"}
# The records that keep ICD-10, by use case: a physician wrote them, or they go to a medical plan. Every other record has none.
MEDICAL_RECORDS = {
    "uc01-medical-to-dental": {"condition-john-smith-tongue-cancer", "servicerequest-dental-referral"},
    "uc02a-surgical-extraction": set(),
    "uc02b-commercial-implant": set(),
    "uc03-pediatric-referral": {"condition-e10-9-diabetes", "condition-k05-00-gingivitis", "condition-z77-22-tobacco", "observation-tobacco-smoke", "servicerequest-referral"},
    "uc04a-teledentistry-commercial": set(),
    "uc05-sleep-apnea": {"condition-maya-hypertension", "condition-maya-obesity", "condition-maya-osa", "diagnosticreport-initial-hsat", "diagnosticreport-followup-hsat",
                         "claim-e0486-priorauth", "claim-e0486-medical", "eob-e0486-medical", "eob-e0486-claims-sharing", "insplan-florida-blue-myblue-hmo-2026",
                         "lib-florida-blue-e0486-pa-logic", "questionnaire-florida-blue-e0486-pa-dtr", "questionnaireresponse-e0486-pa-dtr"},
    "uc07-pediatric-rootcanal": {"condition-asthma"},
    "uc08-kidney": {"condition-angela-dialysis-dependence", "condition-angela-esrd", "condition-angela-hypertensive-ckd", "condition-angela-insulin-use", "condition-angela-t2dm-ckd",
                    "documentreference-referral-note", "servicerequest-dental-clearance-referral"},
    "g10-patient-api": {"joe-condition-asthma"},
}
# Written by a dentist and still coded: a form for a medical plan, and Joe's asthma, on which the owner is to decide
CODED_BY_A_DENTIST = {"questionnaireresponse-e0486-pa-dtr", "condition-asthma", "joe-condition-asthma"}
TOOTH_CODE_BY_A_PHYSICIAN = {"condition-k05-00-gingivitis", "servicerequest-referral"}     # UC03, the pediatrician's gingivitis
DENTIST = re.compile(r"\bD(DS|MD)\b|(role|pract)-(max-garcia|mary-parker|parker|maxil|bellweather|watson|nair|webb|daniel-mercer|samuel-okafor)")
CDT = "http://www.ada.org/cdt"
ICD = re.compile(r"(?i:icd-?10|\bICD\b)|2\.16\.840\.1\.113883\.6\.90|\b[A-TV-Z]\d[0-9AB]\.\d")
TOOTH_ICD = re.compile(r"\bK(0\d|1[0-4])\.\d", re.I)      # the ICD-10 codes for teeth, gums and jaws

def objects(x):
    """Every object in it, at any depth."""
    if isinstance(x, dict):
        yield x
    for y in x.values() if isinstance(x, dict) else x if isinstance(x, list) else []:
        yield from objects(y)

def records(folder):
    """Every record in a use case, with its file name. A Bundle counts as the records in it."""
    for path in (v.DATA / "purpose-built" / folder).rglob("*.json"):
        for r in objects(json.loads(path.read_text(encoding="utf-8"))):
            if r.get("resourceType", "Bundle") != "Bundle":
                yield path.name, r

def writers(r):
    """Who wrote it. The performer of a referral only receives it."""
    return json.dumps([r.get(k) for k in ("recorder", "asserter", "requester", "author", *(["performer"] if r["resourceType"] != "ServiceRequest" else []))])

def is_dental(r):
    kind = r.get("resourceType")
    if kind in ("Claim", "ExplanationOfBenefit", "ClaimResponse"):
        return r.get("insurer", {}).get("reference") not in MEDICAL_PLANS
    if kind in ("PlanDefinition", "Library"):
        return r.get("id") not in MEDICAL_RULES
    form = r.get("url") or r.get("id", "") if kind == "Questionnaire" else r.get("questionnaire", "") if kind == "QuestionnaireResponse" else None
    return form is not None and not form.endswith(MEDICAL_FORMS)

def attached(r):
    """The text attachments inside a record, decoded."""
    for a in objects(r):
        if isinstance(a.get("data"), str) and a.get("contentType", "").startswith("text/"):
            yield base64.b64decode(a["data"]).decode("utf-8")

def icd(r):
    """The first sign of an ICD code in a record, its text or its attachments."""
    return next((found[0] for text in (json.dumps(r), *attached(r)) if (found := ICD.search(text))), None)

def problems(r):
    parts = list(objects(r))
    if any("diagnosis" in p or "diagnosisSequence" in p for p in parts):
        yield "a diagnosis"
    if found := icd(r):
        yield f"an ICD code: {found}"
    if any(c.get("system") != CDT for p in parts for c in p.get("productOrService", {}).get("coding", [])):
        yield "a procedure code that is not CDT"

class DentalClaims(unittest.TestCase):
    def test_cdt_only(self):
        found, seen = [], set()
        for path in v.DATA.rglob("*.json"):
            for r in objects(json.loads(path.read_text(encoding="utf-8"))):
                if is_dental(r):
                    seen.add((r["resourceType"], r["id"]))
                    found += [f"{path.name}: {r['id']}: {p}" for p in problems(r)]
        self.assertGreaterEqual(len(seen), 12)
        self.assertEqual([], found)
    def test_no_dental_icd_code_in_a_note(self):
        found = [p.name for p in v.DATA.rglob("*.txt") if TOOTH_ICD.search(p.read_text(encoding="utf-8"))]
        for path in v.DATA.rglob("*.json"):
            found += [path.name for text in attached(json.loads(path.read_text(encoding="utf-8"))) if TOOTH_ICD.search(text)]
        self.assertEqual([], found)
    def test_no_icd_code_in_a_dental_record(self):
        self.assertEqual(set(MEDICAL_RECORDS), {p.name for p in (v.DATA / "purpose-built").iterdir() if p.is_dir()}, "a new use case needs a line in MEDICAL_RECORDS")
        found = []
        for folder, medical in MEDICAL_RECORDS.items():
            for name, r in records(folder):
                if r.get("id") not in medical:
                    found += [f"{name}: {r.get('id')}: {icd(r)}"] * bool(icd(r))
                    continue
                if TOOTH_ICD.search(json.dumps(r)) and r["id"] not in TOOTH_CODE_BY_A_PHYSICIAN:
                    found.append(f"{name}: {r['id']}: a dental ICD code")
                if DENTIST.search(writers(r)) and r["id"] not in CODED_BY_A_DENTIST:
                    found.append(f"{name}: {r['id']}: written by a dentist, so it cannot keep ICD-10")
        self.assertEqual([], found)
    def test_the_dentists_exam_and_radiograph_have_cdt_codes(self):
        """In the record's own file and in every Bundle from that interaction on. The number is how many files hold it."""
        uc02 = {"procedure-limited-oral-evaluation": ("D0140", 6), "procedure-periapical-radiograph": ("D0220", 6), "diagnosticreport-periapical-radiograph": ("D0220", 6)}
        for folder, wanted in {"uc02a-surgical-extraction": uc02, "uc02b-commercial-implant": uc02, "uc04a-teledentistry-commercial": {"diagnosticreport-periapical": ("D0220", 4)},
                               "g10-patient-api": {"sarah-diagnosticreport-periapical": ("D0220", 2)}}.items():
            for id, (code, files) in wanted.items():
                held = [any(c.get("system") == CDT and c.get("code") == code for c in r["code"].get("coding", [])) for _, r in records(folder) if r.get("id") == id]
                self.assertEqual([True] * files, held, f"{folder}: {id}: {code}")
    def test_a_relapse_is_caught(self):
        claim = lambda **more: {"resourceType": "Claim", "id": "c", "insurer": {"reference": "Organization/org-dentaquest"}, **more}
        form = lambda answer: {"resourceType": "QuestionnaireResponse", "questionnaire": "https://x/questionnaire-ctdhp-d4341-pa-dtr", "item": [{"answer": [answer]}]}
        code = lambda system, code: {"productOrService": {"coding": [{"system": system, "code": code}]}}
        self.assertEqual([], list(problems(claim(item=[code(CDT, "D7210")]))))
        for bad in (claim(diagnosis=[{"diagnosisCodeableConcept": {"text": "abscess"}}]), claim(item=[{"diagnosisSequence": [1]}]),
                    claim(type={"coding": [{"code": "professional"}]}, diagnosis=[{}]), claim(text={"div": "abscess (K04.7)"}),
                    claim(supportingInfo=[{"code": {"coding": [{"system": "http://hl7.org/fhir/sid/icd-10-cm", "code": "K047"}]}}]),
                    claim(item=[{"detail": [code("http://www.ama-assn.org/go/cpt", "41899")]}]),
                    form({"valueString": "abscess (K04.7)"}), form({"valueCoding": {"system": "http://hl7.org/fhir/sid/icd-10-cm"}}), form({"valueString": "the ICD code"}),
                    claim(supportingInfo=[{"valueAttachment": {"contentType": "text/plain", "data": base64.b64encode(b"fracture S02.5XXA").decode()}}]),
                    {"resourceType": "PlanDefinition", "id": "plandef-ctdhp-d4341-pa-rule", "description": "Requires ICD-10-CM K05.211"}):
            self.assertTrue(is_dental(bad) and list(problems(bad)), bad)
    def test_medical_claims_keep_their_codes(self):
        self.assertFalse(is_dental({"resourceType": "Claim", "insurer": {"reference": "Organization/org-ibx"}}))

if __name__ == "__main__":
    unittest.main()
