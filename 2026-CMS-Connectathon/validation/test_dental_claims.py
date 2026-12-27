"""Dental claims are CDT only: no diagnosis and no ICD code on a claim, prior authorization, EOB or form for a dental plan.
A dental diagnosis is text everywhere. A medical diagnosis, such as asthma or diabetes, keeps its ICD-10 code, whoever recorded it."""
import base64
import json
import re
import unittest
import validate as v

MEDICAL_PLANS = {"Organization/org-ibx", "Organization/org-florida-blue-hmo", "Organization/org-humana"}     # every other payer is a dental plan
MEDICAL_FORMS = ("questionnaire-ibx-imrt-pa-dtr", "florida-blue-e0486-pa-dtr")
MEDICAL_RULES = {"plandef-ibx-imrt-pa-rule", "lib-ibx-imrt-pa-logic", "plandef-florida-blue-e0486-pa-rule", "lib-florida-blue-e0486-pa-logic"}
GINGIVITIS = {"condition-k05-00-gingivitis", "servicerequest-referral"}     # UC03: a pediatrician's own finding and referral, which keep K05.00
CDT = "http://www.ada.org/cdt"
ICD = re.compile(r"(?i:icd-?10|\bICD\b)|2\.16\.840\.1\.113883\.6\.90|\b[A-TV-Z]\d[0-9AB]\.\d")
TOOTH_ICD = re.compile(r"\b(K(0\d|1[0-4])(\.\d+|\d+)|S02\.?5|S03\.?2|M2[67]\.?\d|Z01\.?2|R68\.?84)", re.I)      # the ICD-10 codes for teeth, gums and jaws, with or without the dot
DENTAL_DIAGNOSIS = re.compile("caries|pulpitis|abscess|non-restorable|periodontitis|gingivitis|retained roots|impaction", re.I)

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
    def test_a_dental_diagnosis_has_no_icd_code(self):
        found, medical = [], 0
        for path in v.DATA.rglob("*.json"):
            for r in objects(json.loads(path.read_text(encoding="utf-8"))):
                if r.get("resourceType", "Bundle") == "Bundle":
                    continue
                medical += r["resourceType"] == "Condition" and bool(icd(r))
                if r["resourceType"] in ("Claim", "ClaimResponse", "ExplanationOfBenefit") and not is_dental(r):
                    continue     # a medical plan gets ICD-10
                codes = {m[0] for m in TOOTH_ICD.finditer(json.dumps(r))}
                if "uc03-pediatric-referral" in path.parts and r["id"] in GINGIVITIS:
                    codes.discard("K05.00")
                found += [f"{path.name}: {r.get('id')}: {code}" for code in codes]
        self.assertEqual([], found)
        self.assertGreater(medical, 0)
    def test_a_medical_diagnosis_keeps_its_code(self):
        """Every Condition has an ICD-10 code, unless its text is a dental diagnosis."""
        for path in v.DATA.rglob("*.json"):
            for r in objects(json.loads(path.read_text(encoding="utf-8"))):
                if r.get("resourceType") == "Condition" and not DENTAL_DIAGNOSIS.search(r["code"].get("text", "")):
                    self.assertTrue(any("icd-10" in c.get("system", "") and c.get("code") for c in r["code"].get("coding", [])), f"{path.name}: {r['id']}")
    def test_the_diabetes_code_travels_in_uc03(self):
        held = [(name, r["id"], "E10.9" in json.dumps(r)) for name, r in records("uc03-pediatric-referral")
                if r.get("id") in ("condition-periodontitis", "clinicalimpression-summary-endocrinologist", "servicerequest-referral")]
        self.assertEqual(3, len({id for _, id, _ in held}))
        self.assertEqual([], [h for h in held if not h[2]])
    def test_the_dentists_exam_and_radiograph_have_cdt_codes(self):
        """In the record's own file and in every Bundle from that interaction on. The number is how many files hold it."""
        uc02 = {"procedure-limited-oral-evaluation": ("D0140", 6), "procedure-periapical-radiograph": ("D0220", 6), "diagnosticreport-periapical-radiograph": ("D0220", 6)}
        for folder, wanted in {"uc02a-surgical-extraction": uc02, "uc02b-commercial-implant": uc02, "uc01-medical-to-dental": {"procedure-john-comprehensive-evaluation": ("D0150", 5), "diagnosticreport-periapical": ("D0220", 5), "diagnosticreport-periapical-tooth30": ("D0230", 5)},
                               "uc04a-teledentistry-commercial": {"procedure-sarah-limited-evaluation": ("D0140", 4), "diagnosticreport-periapical": ("D0220", 4)},
                               "uc05-sleep-apnea": {"procedure-maya-comprehensive-evaluation": ("D0150", 4)},
                               "g10-patient-api": {"sarah-procedure-limited-evaluation": ("D0140", 2), "sarah-diagnosticreport-periapical": ("D0220", 2)}}.items():
            for id, (code, files) in wanted.items():
                held = [any(c.get("system") == CDT and c.get("code") == code for c in r["code"].get("coding", [])) for _, r in records(folder) if r.get("id") == id]
                self.assertEqual([True] * files, held, f"{folder}: {id}: {code}")
    def test_the_bundles_hold_the_files(self):
        """UC01, UC03 and others have their own test. The referral in UC04a's fourth bundle is a known difference."""
        for folder in ("uc04a-teledentistry-commercial", "uc05-sleep-apnea", "g10-patient-api"):
            read = lambda paths: [json.loads(p.read_text(encoding="utf-8")) for p in paths]
            inside = [*(v.DATA / "durable").rglob("*.json"), *(v.DATA / "purpose-built" / folder).rglob("*.json")]
            files = read(p for p in inside if not p.name.endswith("bundle.json"))
            for path in (p for p in inside if p.name.endswith("bundle.json")):
                other = {e["resource"]["id"] for e in read([path])[0]["entry"] if e["resource"] not in files}
                self.assertEqual({"servicerequest-referral"} if path.name == "interaction-04-bundle.json" and "uc04a" in folder else set(), other, path.name)
    def test_the_exam_is_on_the_claim_in_uc04a(self):
        claims = [r for _, r in records("uc04a-teledentistry-commercial") if r.get("id") == "eob-inoffice-claims-sharing"]
        for claim in claims:
            self.assertEqual([(1, "D0140"), (2, "D0220"), (3, "D3310"), (4, "D2330")], [(i["sequence"], i["productOrService"]["coding"][0]["code"]) for i in claim["item"]])
        self.assertEqual(2, len(claims))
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
        for plan in ("org-ibx", "org-humana"):
            self.assertFalse(is_dental({"resourceType": "Claim", "insurer": {"reference": f"Organization/{plan}"}}))

if __name__ == "__main__":
    unittest.main()
