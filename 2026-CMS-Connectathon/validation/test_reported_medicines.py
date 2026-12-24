"""The medicines a patient shared from an app travel with the referral (UC01, UC03)."""
import json
import unittest
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "fhir-resources" / "purpose-built"
UC01, UC03 = "uc01-medical-to-dental", "uc03-pediatric-referral"
MEDICINES = {
    UC01: ["medrequest-john-smith-lisinopril", "medrequest-john-smith-atorvastatin",
           "medrequest-john-smith-oxycodone-apap"],
    UC03: ["medicationrequest-insulin-lispro"],
}
REFERRAL_FILES = {
    UC01: ["interaction-01/servicerequest-dental-referral", "interaction-03/servicerequest-dental-referral-completed"],
    UC03: ["interaction-01/servicerequest-referral", "interaction-04/servicerequest-referral-completed"],
}
REFERRAL_IDS = {UC01: "servicerequest-dental-referral", UC03: "servicerequest-referral"}
BUNDLES = {UC01: 4, UC03: 5}


def read(path):
    return json.loads(path.read_text())


def by_reference(resources):
    return {f"{r['resourceType']}/{r['id']}": r for r in resources}


class ReportedMedicines(unittest.TestCase):
    def check(self, where, referral, available, medicines):
        """The referral names each medicine, directly or through a List, and the medicine is there, marked as reported."""
        carried = [i.get("reference") for i in referral.get("supportingInfo", [])]
        for reference in list(carried):
            if str(reference).startswith("List/"):
                self.assertIn(reference, available, where)
                carried += [e["item"]["reference"] for e in available[reference].get("entry", [])]
        for medicine in medicines:
            with self.subTest(where=where, medicine=medicine):
                self.assertIn(f"MedicationRequest/{medicine}", carried)
                self.check_medicine(available, medicine)

    def check_medicine(self, available, medicine):
        self.assertIn(f"MedicationRequest/{medicine}", available)
        record = available[f"MedicationRequest/{medicine}"]
        self.assertEqual(("plan", True), (record["intent"], record["reportedBoolean"]))
        self.assertNotIn("requester", record)

    def test_files(self):
        for folder, medicines in MEDICINES.items():
            available = by_reference(r for r in map(read, sorted((DATA / folder).rglob("*.json")))
                                     if r.get("resourceType") not in (None, "Bundle") and "id" in r)
            for name in REFERRAL_FILES[folder]:
                self.check(name, read(DATA / folder / "interactions" / f"{name}.json"), available, medicines)

    def test_bundles(self):
        for folder, medicines in MEDICINES.items():
            for number in range(1, BUNDLES[folder] + 1):
                name = f"interaction-{number:02}"
                bundle = read(DATA / folder / "interactions" / name / f"{name}-bundle.json")
                available = by_reference(e["resource"] for e in bundle["entry"])
                self.check(f"{folder} {name}", available[f"ServiceRequest/{REFERRAL_IDS[folder]}"], available, medicines)

    def test_records_sent_before_the_visit(self):
        path = DATA / UC03 / "interactions" / "interaction-02" / "bundle-preencounter-records.json"
        self.check_medicine(by_reference(e["resource"] for e in read(path)["entry"]), MEDICINES[UC03][0])


if __name__ == "__main__":
    unittest.main()
