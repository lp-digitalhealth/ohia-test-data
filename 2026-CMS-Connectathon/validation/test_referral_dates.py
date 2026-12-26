"""A referral says by which date the patient should be seen, never how urgent it is (UC01, UC04a, UC08)."""
import json
import unittest
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "fhir-resources" / "purpose-built"
SEEN_BY = {"servicerequest-dental-referral": "2026-07-27", "servicerequest-referral": "2026-07-15",
           "sarah-servicerequest-referral": "2026-07-15", "servicerequest-oral-evaluation-referral": "2027-02-16"}
FOLDERS = ("uc01-medical-to-dental", "uc04a-teledentistry-commercial", "uc08-kidney", "g10-patient-api/sarah-okonkwo")


def resources(node):
    if isinstance(node, dict):
        if "resourceType" in node:
            yield node
        node = list(node.values())
    if isinstance(node, list):
        for child in node:
            yield from resources(child)


class ReferralDates(unittest.TestCase):
    def test_a_date_and_no_priority(self):
        seen = set()
        for path in (p for f in FOLDERS for p in (DATA / f).rglob("*.json")):
            for r in resources(json.loads(path.read_text(encoding="utf-8"))):
                with self.subTest(file=str(path.relative_to(DATA)), id=r.get("id")):
                    if r["resourceType"] == "ServiceRequest" and r.get("id") in SEEN_BY:
                        seen.add(r["id"])
                        self.assertNotIn("priority", r)
                        self.assertEqual({"end": SEEN_BY[r["id"]]}, r.get("occurrencePeriod"))
                    elif r["resourceType"] == "Task":
                        self.assertNotIn("priority", r)
        self.assertEqual(set(SEEN_BY), seen)


if __name__ == "__main__":
    unittest.main()
