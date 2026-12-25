"""UC01: the FHIR data tells the story in the use case, and each Bundle holds the same records as the files."""
import base64
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "fhir-resources"
UC01 = DATA / "purpose-built" / "uc01-medical-to-dental"
PAYER = [DATA / "durable" / f for f in ("insurance-plans/insplan-ibx-pc65ppo.json", "cds-hooks/cds-hooks-discovery-ibx.json",
         "payer-rules/questionnaires/questionnaire-ibx-imrt-pa-dtr.json", "payer-rules/libraries/lib-ibx-imrt-pa-logic.json",
         "payer-rules/plan-definitions/plandef-ibx-imrt-pa-rule.json")]
DOCUMENTS = [*(ROOT / "use-cases" / "UC01-medical-to-dental-tongue-cancer").rglob("*.md"), *(ROOT / "companion-guides").glob("UC01*.md"),
             *(ROOT / "hl7v2").rglob("OMG*.hl7"), UC01 / "interactions" / "README.md"]
# The old story: a clearance, an implant, a visit code for the referral, a 45 Gy limit, tooth 17 taken out
OLD_STORY = re.compile(r"clearance|cleared for|implant|D6010|99242|45 Gy|extraction-tooth17", re.I)


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def key(resource):
    return f"{resource['resourceType']}/{resource['id']}"


def interaction(number, name):
    return read(UC01 / "interactions" / f"interaction-{number:02}" / f"{name}.json")


def bundle(number):
    return {key(e["resource"]): e["resource"] for e in interaction(number, f"interaction-{number:02}-bundle")["entry"]}


def references(node):
    if isinstance(node, dict):
        if isinstance(node.get("reference"), str):
            yield node["reference"]
        for value in node.values():
            yield from references(value)
    elif isinstance(node, list):
        for value in node:
            yield from references(value)


class Story(unittest.TestCase):
    def test_nothing_is_left_of_the_old_story(self):
        for path in [*UC01.rglob("*.json"), *PAYER, *DOCUMENTS]:
            with self.subTest(path=path.relative_to(ROOT).as_posix()):
                self.assertIsNone(OLD_STORY.search(path.read_text(encoding="utf-8")))

    def test_the_referral_task(self):
        steps = [(1, "task-360x-dental-referral", "requested", None),
                 (1, "task-360x-dental-referral-accepted", "accepted", "2026-07-07T08:00:00-04:00"),
                 (2, "task-360x-dental-referral-dose-request", "accepted", "2026-07-09T15:30:00-04:00"),
                 (3, "task-360x-dental-referral-in-progress", "in-progress", "2026-07-14T10:00:00-04:00"),
                 (3, "task-360x-dental-referral-completed", "completed", "2026-07-28T11:30:00-04:00")]
        for number, name, status, modified in steps:
            with self.subTest(name=name):
                task = interaction(number, name)
                self.assertEqual((status, modified), (task["status"], task.get("lastModified")))
                self.assertEqual(status != "requested", "owner" in task)

    def test_the_report_answers_the_open_item(self):
        report = {"reference": "DiagnosticReport/diagnosticreport-oral-evaluation"}
        required = {i["linkId"] for i in read(PAYER[2])["item"] if i["required"]}
        answers = lambda form: {i["linkId"]: i["answer"][0] for i in form["item"] if "answer" in i}
        first = interaction(1, "questionnaireresponse-imrt-pa-dtr")
        last = interaction(4, "questionnaireresponse-imrt-pa-dtr-completed")
        self.assertEqual(("in-progress", {"4"}), (first["status"], required - set(answers(first))))
        self.assertEqual(("completed", required), (last["status"], set(answers(last))))
        self.assertEqual(report["reference"], answers(last)["4"]["valueReference"]["reference"])
        outputs = [o["valueReference"]["reference"] for o in interaction(3, "task-360x-dental-referral-completed")["output"]]
        self.assertIn(report["reference"], outputs)

    def test_the_report_sent_to_the_plan_is_the_same(self):
        report = interaction(3, "diagnosticreport-oral-evaluation")["presentedForm"][0]["data"]
        attached = interaction(4, "documentreference-oral-evaluation-report")
        self.assertEqual(base64.b64decode(report), base64.b64decode(attached["content"][0]["attachment"]["data"]))
        self.assertIn(key(attached), list(references(interaction(4, "claim-imrt-priorauth")["supportingInfo"])))

    def test_only_teeth_4_and_30_are_extracted(self):
        done = {k: v for k, v in bundle(4).items() if v["resourceType"] == "Procedure"}
        self.assertEqual({"4", "30"}, {p["bodySite"][0]["coding"][0]["code"] for p in done.values()})
        self.assertEqual({"D7210"}, {p["code"]["coding"][0]["code"] for p in done.values()})

    def test_dental_findings_are_text_and_medical_diagnoses_are_coded(self):
        conditions = {k: v for k, v in bundle(4).items() if v["resourceType"] == "Condition"}
        codes = {k: v["code"].get("coding", [{}])[0].get("code") for k, v in conditions.items()}
        self.assertEqual(3, sum("tooth" in k for k in codes))
        self.assertEqual({"C02.1", "C77.0", "G89.3", "I10", "E78.5", "Z87.891"}, {c for k, c in codes.items() if "tooth" not in k})
        self.assertEqual({None}, {c for k, c in codes.items() if "tooth" in k})


class Bundles(unittest.TestCase):
    def test_every_reference_is_in_the_bundle(self):
        for number in range(1, 5):
            records = bundle(number)
            missing = {r for v in records.values() for r in references(v) if r not in records}
            self.assertEqual(set(), missing, f"interaction {number}")

    def test_bundles_hold_the_files(self):
        files = {}
        for path in [*(DATA / "durable").rglob("*.json"), *UC01.rglob("*.json")]:
            content = read(path)
            if content.get("resourceType") not in (None, "Bundle"):
                files.setdefault(key(content), []).append(content)
        for path in UC01.rglob("*bundle.json"):
            for entry in read(path)["entry"]:
                name = key(entry["resource"])
                self.assertEqual({"method": "PUT", "url": name}, entry["request"])
                self.assertIn(entry["resource"], files.get(name, []), f"{path.name}: {name} differs from its file")


if __name__ == "__main__":
    unittest.main()
