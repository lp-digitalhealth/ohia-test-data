"""Dental claims are CDT only: no diagnosis and no ICD code on a claim, prior authorization or EOB for a dental plan, nor in its forms or notes."""
import base64
import json
import re
import unittest
import validate as v

MEDICAL_PLANS = {"Organization/org-ibx", "Organization/org-florida-blue-hmo"}     # every other payer is a dental plan
MEDICAL_FORMS = ("questionnaire-ibx-imrt-pa-dtr", "florida-blue-e0486-pa-dtr")
CDT = "http://www.ada.org/cdt"
ICD = re.compile(r"icd-?10|\bICD\b|\b[A-TV-Z]\d\d\.\d", re.I)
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
    form = r.get("url") or r.get("id", "") if kind == "Questionnaire" else r.get("questionnaire", "") if kind == "QuestionnaireResponse" else None
    return form is not None and not form.endswith(MEDICAL_FORMS)

def problems(r):
    parts = list(objects(r))
    if any("diagnosis" in p or "diagnosisSequence" in p for p in parts):
        yield "a diagnosis"
    if found := ICD.search(json.dumps(r)):
        yield f"an ICD code: {found[0]}"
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
            for a in objects(json.loads(path.read_text(encoding="utf-8"))):
                if isinstance(a.get("data"), str) and a.get("contentType", "").startswith("text/"):
                    found += [path.name] * bool(TOOTH_ICD.search(base64.b64decode(a["data"]).decode("utf-8")))
        self.assertEqual([], found)
    def test_dental_only_use_cases_have_no_dental_icd_code(self):
        for folder in ("uc02a-surgical-extraction", "uc02b-commercial-implant", "uc04a-teledentistry-commercial", "uc07-pediatric-rootcanal"):
            files = list((v.DATA / "purpose-built" / folder).rglob("*.json"))
            self.assertTrue(files, folder)
            self.assertEqual([], [p.name for p in files if TOOTH_ICD.search(p.read_text(encoding="utf-8"))])
    def test_the_dentist_in_uc03_writes_no_icd_code(self):
        """UC03 mixes a pediatrician's records, which keep ICD-10, with a dentist's, which have none."""
        def writer(r):
            who = [r.get(k) for k in ("recorder", "asserter", "assessor", "requester", "author")] + [r.get("performer") if r["resourceType"] == "Observation" else None]
            return json.dumps(who)
        dental, found = set(), []
        for path in (v.DATA / "purpose-built" / "uc03-pediatric-referral").rglob("*.json"):
            for r in objects(json.loads(path.read_text(encoding="utf-8"))):
                if "resourceType" in r and "role-watson" in writer(r):
                    dental.add(r["id"])
                    found += [f"{path.name}: {r['id']}"] * bool(ICD.search(json.dumps(r)))
        self.assertGreaterEqual(len(dental), 5)
        self.assertEqual([], found)
    def test_a_relapse_is_caught(self):
        claim = lambda **more: {"resourceType": "Claim", "id": "c", "insurer": {"reference": "Organization/org-dentaquest"}, **more}
        form = lambda answer: {"resourceType": "QuestionnaireResponse", "questionnaire": "https://x/questionnaire-ctdhp-d4341-pa-dtr", "item": [{"answer": [answer]}]}
        code = lambda system, code: {"productOrService": {"coding": [{"system": system, "code": code}]}}
        self.assertEqual([], list(problems(claim(item=[code(CDT, "D7210")]))))
        for bad in (claim(diagnosis=[{"diagnosisCodeableConcept": {"text": "abscess"}}]), claim(item=[{"diagnosisSequence": [1]}]),
                    claim(type={"coding": [{"code": "professional"}]}, diagnosis=[{}]), claim(text={"div": "abscess (K04.7)"}),
                    claim(supportingInfo=[{"code": {"coding": [{"system": "http://hl7.org/fhir/sid/icd-10-cm", "code": "K047"}]}}]),
                    claim(item=[{"detail": [code("http://www.ama-assn.org/go/cpt", "41899")]}]),
                    form({"valueString": "abscess (K04.7)"}), form({"valueCoding": {"system": "http://hl7.org/fhir/sid/icd-10-cm"}}), form({"valueString": "the ICD code"})):
            self.assertTrue(is_dental(bad) and list(problems(bad)), bad)
    def test_medical_claims_keep_their_codes(self):
        self.assertFalse(is_dental({"resourceType": "Claim", "insurer": {"reference": "Organization/org-ibx"}}))

if __name__ == "__main__":
    unittest.main()
