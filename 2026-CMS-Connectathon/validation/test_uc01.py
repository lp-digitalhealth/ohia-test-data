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
PEOPLE = [p for n in ("whitfield", "bellweather", "nandakumar", "osei", "feldstrand", "calloway", "fccc", "penndental", "ibx", "schuylkill")
          for p in DATA.glob(f"durable/*/*{n}*.json")]
DOCUMENTS = [*(ROOT / "use-cases" / "UC01-medical-to-dental-tongue-cancer").rglob("*.md"), *(ROOT / "companion-guides").glob("UC01*.md"),
             *(ROOT / "hl7v2").rglob("OMG*.hl7"), UC01 / "interactions" / "README.md"]
# The old story: a clearance, an implant, a visit code for the referral, a 45 Gy limit, tooth 17 taken out
OLD_STORY = re.compile(r"clearance|cleared for|implant|Dosimetric Dental|D6010|99242|45 Gy|extraction-tooth17", re.I)


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def decoded(node):
    """The text inside base64 attachments, which a search of the raw file does not see."""
    if isinstance(node, dict):
        if isinstance(node.get("data"), str) and "contentType" in node:
            yield base64.b64decode(node["data"]).decode("utf-8", "replace")
        node = list(node.values())
    if isinstance(node, list):
        for value in node:
            yield from decoded(value)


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
        for path in [*UC01.rglob("*.json"), *PAYER, *PEOPLE, *DOCUMENTS]:
            with self.subTest(path=path.relative_to(ROOT).as_posix()):
                text = [path.read_text(encoding="utf-8")]
                if path.suffix == ".json":
                    text += decoded(read(path))
                self.assertIsNone(OLD_STORY.search("\n".join(text)))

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

    def test_the_dose(self):
        dose = interaction(2, "observation-tooth30-radiation-dose")
        self.assertEqual(("preliminary", 52, "Gy"), (dose["status"], dose["valueQuantity"]["value"], dose["valueQuantity"]["unit"]))

    def test_the_prior_authorization(self):
        request, answer = interaction(4, "claim-imrt-priorauth"), interaction(4, "claimresponse-imrt-priorauth")
        self.assertEqual(("2026-07-29", "2026-08-04"), (request["created"][:10], answer["created"][:10]))
        self.assertEqual("C02.1", request["diagnosis"][0]["diagnosisCodeableConcept"]["coding"][0]["code"])
        self.assertEqual(["77301", "77338"], [i["productOrService"]["coding"][0]["code"] for i in request["item"]])
        self.assertEqual(5, len(request["supportingInfo"]))
        period = {"start": "2026-08-04", "end": "2027-02-04"}
        self.assertEqual(("IBX-PA-20260804-001", period), (answer["preAuthRef"], answer["preAuthPeriod"]))
        shown = interaction(4, "eob-imrt-priorauth-ppa")
        self.assertEqual((["IBX-PA-20260804-001"], [period]), (shown["preAuthRef"], shown["preAuthRefPeriod"]))

    def test_no_real_phone_number_or_server_address(self):
        for path in [*UC01.rglob("*.json"), *PEOPLE]:
            text = path.read_text(encoding="utf-8")
            exchanges = re.findall(r'"(?:1-)?\(?\d{3}\)?[ -](\d{3})-\d{4}[^"]*"', text)
            self.assertEqual(set(), set(exchanges) - {"555"}, path.name)
            for address in re.findall(r'"address": "(https?://[^"/]+)', text):
                self.assertTrue(address.endswith(".example.org"), f"{path.name}: {address}")

    def test_only_teeth_4_and_30_are_extracted(self):
        done = {k: v for k, v in bundle(4).items() if v["resourceType"] == "Procedure" and v["encounter"]["reference"] != "Encounter/encounter-02-dental-exam"}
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

    def test_only_the_cancer_center_closes_the_referral(self):
        steps = [("requested", "active"), ("accepted", "active"), ("completed", "active"), ("completed", "completed")]
        for number, expected in enumerate(steps, 1):
            records = bundle(number)
            found = tuple(records[k]["status"] for k in ("Task/task-360x-dental-referral", "ServiceRequest/servicerequest-dental-referral"))
            self.assertEqual(expected, found, f"interaction {number}")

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
