"""The medicines a patient shared from an app travel with the referral (UC01, UC03)."""
import json
import unittest
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "fhir-resources" / "purpose-built"
REFERRALS = {
    "uc01-medical-to-dental": ["medrequest-john-smith-lisinopril", "medrequest-john-smith-atorvastatin", "medrequest-john-smith-oxycodone-apap"],
    "uc03-pediatric-referral": ["medicationrequest-insulin-lispro"],
}


def resources(node):
    if isinstance(node, dict):
        if "resourceType" in node:
            yield node
        for value in node.values():
            yield from resources(value)
    elif isinstance(node, list):
        for value in node:
            yield from resources(value)


class ReportedMedicines(unittest.TestCase):
    def test_travel_with_the_referral(self):
        for folder, medicines in REFERRALS.items():
            for bundle in [None, *sorted((DATA / folder).glob("interactions/*/interaction-??-bundle.json"))]:
                paths = [bundle] if bundle else sorted((DATA / folder).rglob("*.json"))
                found = [r for p in paths for r in resources(json.loads(p.read_text()))]
                lists = {f"List/{r['id']}": [e["item"]["reference"] for e in r.get("entry", [])]
                         for r in found if r["resourceType"] == "List"}
                referrals = [r for r in found if r["resourceType"] == "ServiceRequest"
                             and any("dental-referral" in p for p in r.get("meta", {}).get("profile", []))]
                self.assertTrue(referrals, bundle or folder)
                for referral in referrals:
                    carried = [i.get("reference") for i in referral.get("supportingInfo", [])]
                    carried += [m for c in carried for m in lists.get(c, [])]
                    for medicine in medicines:
                        with self.subTest(where=str(bundle or folder), medicine=medicine):
                            self.assertIn(f"MedicationRequest/{medicine}", carried)

    def test_are_marked_as_reported(self):
        for folder, medicines in REFERRALS.items():
            for path in (DATA / folder).rglob("*.json"):
                for r in resources(json.loads(path.read_text())):
                    if r["resourceType"] == "MedicationRequest" and r["id"] in medicines:
                        with self.subTest(file=path.name, medicine=r["id"]):
                            self.assertEqual("plan", r["intent"])
                            self.assertIs(True, r["reportedBoolean"])
                            self.assertNotIn("requester", r)


if __name__ == "__main__":
    unittest.main()
