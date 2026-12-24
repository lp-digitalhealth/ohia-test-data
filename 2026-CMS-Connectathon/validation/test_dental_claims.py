"""Dental claims are CDT only: no diagnosis and no ICD code on a claim, prior authorization or EOB for a dental plan, nor in its forms or notes."""
import base64
import json
import re
import unittest
import validate as v

MEDICAL_PLANS = {"Organization/org-ibx", "Organization/org-florida-blue-hmo", "Organization/org-humana"}     # every other payer is a dental plan
MEDICAL_FORMS = ("questionnaire-ibx-imrt-pa-dtr", "florida-blue-e0486-pa-dtr")
MEDICAL_RULES = {"plandef-ibx-imrt-pa-rule", "lib-ibx-imrt-pa-logic", "plandef-florida-blue-e0486-pa-rule", "lib-florida-blue-e0486-pa-logic"}
DENTAL_FOLDERS = ("uc02a-surgical-extraction", "uc02b-commercial-implant", "uc03-pediatric-referral", "uc04a-teledentistry-commercial", "uc07-pediatric-rootcanal", "g10-patient-api")
# Records of physicians in those folders. They keep ICD-10; every other record there is a dentist's or a dental plan's.
MEDICAL_RECORDS = {"condition-e10-9-diabetes", "condition-k05-00-gingivitis", "condition-z77-22-tobacco", "observation-tobacco-smoke", "servicerequest-referral", "condition-asthma", "joe-condition-asthma"}
CDT = "http://www.ada.org/cdt"
ICD = re.compile(r"(?i:icd-?10|\bICD\b)|2\.16\.840\.1\.113883\.6\.90|\b[A-TV-Z]\d[0-9AB]\.\d")
TOOTH_ICD = re.compile(r"\bK(0\d|1[0-4])\.\d", re.I)      # the ICD-10 codes for teeth, gums and jaws

def objects(x):
    """Every object in it, at any depth."""
    if isinstance(x, dict):
        yield x
    for y in x.values() if isinstance(x, dict) else x if isinstance(x, list) else []:
        yield from objects(y)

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
        for folder in DENTAL_FOLDERS:
            records = [(path.name, r) for path in (v.DATA / "purpose-built" / folder).rglob("*.json") for r in objects(json.loads(path.read_text(encoding="utf-8")))
                       if "resourceType" in r and r["resourceType"] != "Bundle" and not (r.get("id") in MEDICAL_RECORDS and (r["id"] != "servicerequest-referral" or folder.startswith("uc03")))]
            self.assertTrue(records, folder)
            self.assertEqual([], [f"{name}: {r.get('id')}: {icd(r)}" for name, r in records if icd(r)])
    def test_the_dentists_exam_and_radiograph_have_cdt_codes(self):
        expected = {"uc02a-surgical-extraction": {"D0140", "D0220"}, "uc02b-commercial-implant": {"D0140", "D0220"}, "uc04a-teledentistry-commercial": {"D0220"}}
        for folder, wanted in expected.items():
            for path in (v.DATA / "purpose-built" / folder).rglob("interaction-05-bundle.json"):
                clinical = [r for r in objects(json.loads(path.read_text(encoding="utf-8"))) if r.get("resourceType") in ("Procedure", "DiagnosticReport")]
                self.assertLessEqual(wanted, {c.get("code") for r in clinical for c in r["code"].get("coding", []) if c.get("system") == CDT}, folder)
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
