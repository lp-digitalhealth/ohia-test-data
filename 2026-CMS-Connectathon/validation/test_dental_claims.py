"""Dental claims are CDT only: no diagnosis on a claim, prior authorization or EOB for a dental plan, nor an ICD code in its forms."""
import json
import re
import unittest
import validate as v

def resources(r):
    yield r
    for e in r.get("entry", []) if r.get("resourceType") == "Bundle" else []:
        yield from resources(e.get("resource", {}))

def problems(r):
    codes = lambda c: {(x.get("system"), x.get("code")) for x in (c or {}).get("coding", [])}
    if r.get("resourceType") in ("Claim", "ExplanationOfBenefit") and "oral" in {c for _, c in codes(r.get("type"))}:
        if r.get("diagnosis") or any("diagnosisSequence" in i for i in r.get("item", [])):
            yield "a diagnosis"
        if any(s != "http://www.ada.org/cdt" for i in r.get("item", []) for s, _ in codes(i.get("productOrService"))):
            yield "a procedure code that is not CDT"
    if r.get("resourceType") in ("Questionnaire", "QuestionnaireResponse") and re.search(r"\"D\d{4}\b|dentaquest|ctdhp", json.dumps(r), re.I):
        if re.search(r'ICD-10|"valueString": "[A-Z]\d\d\.\d', json.dumps(r["item"])):
            yield "an ICD code"

class DentalClaims(unittest.TestCase):
    def test_cdt_only(self):
        found, claims = [], 0
        for path in v.DATA.rglob("*.json"):
            content = json.loads(path.read_text(encoding="utf-8"))
            for r in resources(content) if isinstance(content, dict) else []:
                claims += r.get("resourceType") in ("Claim", "ExplanationOfBenefit")
                found += [f"{path.name}: {r['id']}: {p}" for p in problems(r)]
        self.assertGreater(claims, 0)
        self.assertEqual([], found)

if __name__ == "__main__":
    unittest.main()
