"""UC04a: the radiograph after treatment travels with the result; the one from before it stays in the office."""
import hashlib
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "fhir-resources"
STEPS = ROOT / "purpose-built/uc04a-teledentistry-commercial/interactions"
STEP4 = STEPS / "interaction-04"
MANIFEST = "List/arex-manifest-posttreatment"


def read(name):
    return json.loads((STEP4 / name).read_text(encoding="utf-8"))


class RadiographAfterTreatment(unittest.TestCase):
    def test_the_file_is_the_one_that_the_entry_describes(self):
        file = (STEP4 / "arex-payloads/radiograph-posttreatment.png").read_bytes()
        attachment = read("arex-entry-posttreatment-periapical.json")["content"][0]["attachment"]
        digest = {e["url"]: e for e in attachment["extension"][0]["extension"]}["value"]["valueString"]
        self.assertEqual((len(file), hashlib.sha256(file).hexdigest()), (attachment["size"], digest))
        self.assertIn("sample image, not this patient", attachment["title"])
        self.assertEqual(file, (ROOT / "sample-images/sample-radiograph-root-canal-front-tooth.png").read_bytes())

    def test_the_task_lists_it_and_the_bundles_hold_the_files(self):
        for step in ("04", "05"):
            entries = json.loads((STEPS / f"interaction-{step}/interaction-{step}-bundle.json").read_text(encoding="utf-8"))["entry"]
            held = {f"{e['resource']['resourceType']}/{e['resource']['id']}": e["resource"] for e in entries}
            self.assertEqual(len(entries), len({e["fullUrl"] for e in entries}))
            for name in ("arex-entry-posttreatment-periapical", "arex-manifest-posttreatment", "arex-provenance-posttreatment",
                         "clinicalimpression-summary", "task-referral-tracking-completed"):
                record = read(name + ".json")
                self.assertEqual(record, held[f"{record['resourceType']}/{record['id']}"], (step, name))
            results = [o["valueReference"]["reference"] for o in held["Task/task-referral-tracking"]["output"]]
            self.assertIn(MANIFEST, results)
            self.assertFalse([r for r in results if r.startswith("ImagingStudy/")], "the radiograph from before the treatment is not sent")


if __name__ == "__main__":
    unittest.main()
