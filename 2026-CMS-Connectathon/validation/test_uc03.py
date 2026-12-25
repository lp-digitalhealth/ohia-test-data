"""UC03: the FHIR data tells the story in the use case, and each Bundle holds the same records as the files."""
import base64
import hashlib
import json
import re
import unittest
from datetime import date, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "fhir-resources"
UC03 = DATA / "purpose-built" / "uc03-pediatric-referral"
PAYER = [p for p in (DATA / "durable").rglob("*.json") if "ctdhp" in p.name]
DOCUMENTS = [*(ROOT / "use-cases" / "UC03-pediatric-referral").rglob("*.md"), *(ROOT / "companion-guides").glob("UC03-*.md"),
             UC03 / "interactions" / "README.md", ROOT / "companion-guides" / "stakeholder-matrix.md"]
# The old story: a chip, a child of six, the old dates, gingivitis that became periodontitis during the wait
OLD_STORY = re.compile(r"chlorhexidine|D4381|\b(six|6)-year|2026-02-28|2026-05-2[189]|2026-09-1[56]|second (dental )?visit|two dental visits|gingivitis has progressed|progress(ed|ion) (to|from)", re.I)
VISIT, APPROVAL = "2026-08-13", "2026-09-02"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def key(resource):
    return f"{resource['resourceType']}/{resource['id']}"


def interaction(number, name):
    return read(UC03 / "interactions" / f"interaction-{number:02}" / f"{name}.json")


def entries(number):
    return [e["resource"] for e in interaction(number, f"interaction-{number:02}-bundle")["entry"]]


def bundle(number):
    return {key(r): r for r in entries(number)}


def references(node):
    if isinstance(node, dict):
        if isinstance(node.get("reference"), str):
            yield node["reference"]
        node = list(node.values())
    if isinstance(node, list):
        for value in node:
            yield from references(value)


def cdt(resource):
    return resource["coding"][0]["code"]


class Story(unittest.TestCase):
    def test_nothing_is_left_of_the_old_story(self):
        for path in [*UC03.rglob("*.json"), *PAYER, *DOCUMENTS]:
            with self.subTest(path=path.relative_to(ROOT).as_posix()):
                self.assertIsNone(OLD_STORY.search(path.read_text(encoding="utf-8")))
        note = interaction(1, "documentreference-oral-health-assessment")["content"][0]["attachment"]["data"]
        self.assertIn("2026-05-14", base64.b64decode(note).decode())

    def test_he_is_seven_at_every_visit(self):
        born = date.fromisoformat(read(UC03 / "base" / "patients" / "patient-timothy-jones.json")["birthDate"])
        for visit in [e for e in bundle(5).values() if e["resourceType"] == "Encounter"]:
            day = date.fromisoformat(visit["period"]["start"][:10])
            self.assertEqual(7, day.year - born.year - ((day.month, day.day) < (born.month, born.day)), visit["id"])

    def test_one_dental_visit_and_the_scaling_is_ordered_not_done(self):
        """The use case ends after the first dental visit. The treatment is assumed to continue."""
        records = bundle(5)
        visits = {k: r["period"]["start"][:10] for k, r in records.items() if r["resourceType"] == "Encounter"}
        self.assertEqual({"Encounter/encounter-01-well-child": "2026-05-14", "Encounter/encounter-03-dental-eval": VISIT}, visits)
        done = [r for r in records.values() if r["resourceType"] == "Procedure"]
        self.assertEqual([("D0150", VISIT), ("D0272", VISIT), ("D1330", VISIT)], sorted((cdt(p["code"]), p["performedDateTime"][:10]) for p in done))
        order = records["ServiceRequest/servicerequest-srp-order"]
        self.assertEqual(("D4341", "active", VISIT), (cdt(order["code"]), order["status"], order["authoredOn"][:10]))
        self.assertIn("ServiceRequest/servicerequest-srp-order", list(references(records["CarePlan/careplan-perio"]["activity"])))

    def test_the_plan_approves_after_the_request(self):
        records = bundle(5)
        self.assertEqual(VISIT, records["Claim/claim-d4341-priorauth"]["created"][:10])
        answer = records["ClaimResponse/claimresponse-d4341-priorauth"]
        self.assertEqual(APPROVAL, answer["created"][:10])
        self.assertEqual(APPROVAL, answer["preAuthPeriod"]["start"])

    def test_every_other_step_is_finished_and_on_its_day(self):
        records = bundle(5)
        expected = {
            "Encounter/encounter-03-dental-eval": "finished", "Task/task-srp-pa-tracking": "completed",
            "Claim/claim-d4341-priorauth": "active", "ClaimResponse/claimresponse-d4341-priorauth": "active",
            "DiagnosticReport/diagnosticreport-bitewings": "final"}
        self.assertEqual(expected, {k: records[k]["status"] for k in expected})
        self.assertEqual({"completed"}, {r["status"] for r in records.values() if r["resourceType"] == "Procedure"})
        answer = records["ClaimResponse/claimresponse-d4341-priorauth"]
        self.assertEqual("complete", answer["outcome"])
        self.assertIn("Approved", json.dumps(answer))
        self.assertEqual(VISIT, records["DiagnosticReport/diagnosticreport-bitewings"]["effectiveDateTime"][:10])
        self.assertEqual(VISIT, records["Appointment/appointment-dental"]["start"][:10])

    def test_the_dentists_diagnosis_is_kept(self):
        code = interaction(3, "condition-periodontitis")["code"]
        self.assertEqual("Aggressive periodontitis, localized, slight", code["text"])
        self.assertNotIn("coding", code)

    def test_both_doctors_hear_on_the_day_of_the_visit(self):
        for name in ("clinicalimpression-summary-pediatrician", "clinicalimpression-summary-endocrinologist"):
            summary = interaction(4, name)
            self.assertEqual(VISIT, summary["date"][:10])
            self.assertRegex(summary["summary"], r"Planned: scaling and root planing.*prior authorization requested\.")
            self.assertNotRegex(summary["summary"], r"(?i)approved|(scaling|scaled|quadrants?)[^.]*(done|completed|performed|today)")

    def test_the_steps_are_in_order(self):
        def at(name, *path):
            value = bundle(5)[name]
            for step in path:
                value = value[step]
            return datetime.fromisoformat(value.replace("Z", "+00:00"))
        steps = [
            at("Encounter/encounter-03-dental-eval", "period", "start"),
            at("DiagnosticReport/diagnosticreport-bitewings", "effectiveDateTime"),
            at("ServiceRequest/servicerequest-srp-order", "authoredOn"),
            at("Encounter/encounter-03-dental-eval", "period", "end"),
            at("QuestionnaireResponse/questionnaireresponse-srp-pa-dtr", "authored"),
            at("List/arex-manifest-pa-radiographs", "date"),
            at("Claim/claim-d4341-priorauth", "created"),
            at("ClinicalImpression/clinicalimpression-summary-pediatrician", "date"),
            at("Task/task-summary-delivery-pediatrician", "lastModified"),
            at("Task/task-referral-tracking", "lastModified"),
            at("ClaimResponse/claimresponse-d4341-priorauth", "created")]
        self.assertEqual(sorted(steps), steps)
        self.assertEqual(at("ClinicalImpression/clinicalimpression-summary-pediatrician", "date"),
                         at("ClinicalImpression/clinicalimpression-summary-endocrinologist", "date"))

    def test_the_dental_practice_accepts_and_books_before_the_visit(self):
        """One Task: sent, accepted with an owner and the appointment, in progress, completed."""
        versions = [interaction(1, "task-referral-tracking"), interaction(1, "task-referral-tracking-accepted"),
                    interaction(3, "task-referral-tracking-inprogress"), interaction(4, "task-referral-tracking-completed")]
        self.assertEqual({"task-referral-tracking"}, {t["id"] for t in versions})
        self.assertEqual(["requested", "accepted", "in-progress", "completed"], [t["status"] for t in versions])
        self.assertNotIn("owner", versions[0])
        for task in versions[1:]:
            self.assertEqual("PractitionerRole/role-watson", task["owner"]["reference"])
            self.assertIn("Appointment/appointment-dental", list(references(task["output"])))
        booked = bundle(2)["Appointment/appointment-dental"]
        self.assertEqual(("booked", versions[1]["lastModified"][:10]), (booked["status"], booked["created"][:10]))

    def test_the_referral_task_moves_forward_and_keeps_its_input(self):
        versions = [interaction(n, name) for n, name in ((1, "task-referral-tracking"), (1, "task-referral-tracking-accepted"),
                    (3, "task-referral-tracking-inprogress"), (4, "task-referral-tracking-completed"))]
        self.assertEqual(["referral-sent", "appointment-booked", "appointment-booked", "outcome-final"],
                         [v["businessStatus"]["coding"][0]["code"] for v in versions])
        for version in versions:
            self.assertEqual(versions[0]["input"], version["input"])

    def test_the_referral_as_sent_does_not_know_the_appointment(self):
        for number, name in ((1, "servicerequest-referral"), (4, "servicerequest-referral-completed")):
            referral = interaction(number, name)
            self.assertNotIn("occurrenceDateTime", referral)
        self.assertNotIn(VISIT, json.dumps(interaction(1, "servicerequest-referral")))

    def test_the_documents_give_the_numbers_in_the_data(self):
        use_case = (ROOT / "use-cases" / "UC03-pediatric-referral" / "UC03-Pediatric-Referral.md").read_text(encoding="utf-8")
        for resource in bundle(5).values():
            if resource["resourceType"] in ("Practitioner", "Organization"):
                for identifier in resource.get("identifier", []):
                    if identifier.get("system", "").endswith("us-npi"):
                        with self.subTest(resource=key(resource)):
                            self.assertIn(identifier["value"], use_case)
        answer = interaction(3, "claimresponse-d4341-priorauth")
        self.assertEqual({answer["preAuthRef"]}, set(re.findall(r"CT-HUSKYB-PA-[\d-]*\d", "".join(d.read_text(encoding="utf-8") for d in DOCUMENTS))))
        self.assertIn(answer["preAuthPeriod"]["end"], use_case)

    def test_the_appointment_is_kept(self):
        self.assertEqual("fulfilled", bundle(3)["Appointment/appointment-dental"]["status"])
        self.assertIn("Appointment/appointment-dental", list(references(bundle(3)["Encounter/encounter-03-dental-eval"]["appointment"])))

    def test_smoke_at_home_is_not_his_own_smoking(self):
        """LOINC 72166-2 is the patient's own smoking status."""
        self.assertNotIn("coding", interaction(1, "observation-tobacco-smoke")["code"])

    def test_the_words_the_dentist_did_not_use(self):
        for name, record in bundle(5).items():
            self.assertNotRegex(json.dumps(record), r"(?i)restoration|early loss", name)

    def test_the_claim_has_only_what_was_done(self):
        claim = interaction(5, "eob-timothy-dental-claims-sharing")
        self.assertEqual("2026-08-14", claim["created"])
        lines = [(cdt(i["productOrService"]), i["servicedDate"]) for i in claim["item"]]
        self.assertEqual([("D0150", VISIT), ("D0272", VISIT), ("D1330", VISIT)], lines)
        self.assertNotIn(interaction(3, "claimresponse-d4341-priorauth")["preAuthRef"], json.dumps(claim))

    def test_the_same_two_areas_everywhere(self):
        areas = {"Lower right quadrant", "Lower left quadrant"}
        self.assertEqual(areas, {i["bodySite"]["text"] for i in interaction(3, "claim-d4341-priorauth")["item"]})
        self.assertIn("lower right, lower left", interaction(3, "servicerequest-srp-order")["code"]["text"])
        for path in DOCUMENTS:
            self.assertNotRegex(path.read_text(encoding="utf-8"), r"(?i)(upper|lower) anterior", path.name)

    def test_the_request_meets_the_pas_profile_parts(self):
        request = interaction(3, "claim-d4341-priorauth")
        self.assertTrue(request["careTeam"][0]["extension"][0]["valueBoolean"])
        for item in request["item"]:
            self.assertEqual("24", item["category"]["coding"][0]["code"])
            self.assertEqual("50", item["locationCodeableConcept"]["coding"][0]["code"])
            self.assertEqual(["HS", "I"], [e["valueCodeableConcept"]["coding"][0]["code"] for e in item["extension"]])

    def test_the_plan_can_get_the_radiographs_in_time(self):
        sent = set(references(interaction(3, "claim-d4341-priorauth")["supportingInfo"]))
        self.assertLessEqual({"DiagnosticReport/diagnosticreport-bitewings", "List/arex-manifest-pa-radiographs"}, sent)
        manifest = interaction(3, "arex-manifest-pa-radiographs")
        self.assertGreater(manifest["extension"][0]["valueInstant"][:10], APPROVAL)
        image = (UC03 / "interactions" / "interaction-03" / "arex-payloads" / "radiograph-pa-bitewing.png").read_bytes()
        for side in ("right", "left"):
            entry = interaction(3, f"arex-entry-pa-bitewing-{side}")
            self.assertIn(key(entry), list(references(manifest["entry"])))
            attachment = entry["content"][0]["attachment"]
            self.assertEqual(len(image), attachment["size"])
            self.assertEqual(hashlib.sha256(image).hexdigest(), attachment["extension"][0]["extension"][1]["valueString"])

    def test_no_real_patient_number_system(self):
        for record in ("Patient/patient-timothy-jones", "Coverage/coverage-timothy-jones-huskyb"):
            for identifier in bundle(5)[record]["identifier"]:
                self.assertRegex(identifier["system"], r"^https://[a-z]+\.example\.org/")

    def test_no_real_server_address(self):
        for name, record in bundle(5).items():
            if record["resourceType"] == "Endpoint":
                self.assertRegex(record["address"], r"^https://[a-z]+\.example\.org/", name)


class Bundles(unittest.TestCase):
    def test_every_reference_is_in_the_bundle(self):
        for number in range(1, 6):
            records = bundle(number)
            missing = {r for v in records.values() for r in references(v) if r not in records}
            self.assertEqual(set(), missing, f"interaction {number}")

    def test_no_record_is_twice_and_none_is_left_out(self):
        for number in range(1, 6):
            names = [key(r) for r in entries(number)]
            self.assertEqual(len(names), len(set(names)), f"interaction {number}")
            for path in (UC03 / "interactions" / f"interaction-{number:02}").glob("*.json"):
                content = read(path)
                if re.match(r"interaction-0\d-bundle", path.name):
                    continue
                # The referral as sent, and as the dentist returns it, is in the Bundle; the next one has the other side's answer
                later = path.name in ("task-referral-tracking-accepted.json", "servicerequest-referral-completed.json")
                self.assertIn(content, entries(number + later), f"interaction {number}: {path.name}")

    def test_the_documents_give_the_right_number_of_entries(self):
        for path in (ROOT / "companion-guides" / "UC03-companion-guide.md", UC03 / "interactions" / "README.md"):
            found = re.findall(r"^\| \[`interaction-0(\d)-bundle\.json`\]\([^)]*\) \| (\d+) \|", path.read_text(encoding="utf-8"), re.M)
            self.assertEqual([(str(n), str(len(entries(n)))) for n in range(1, 6)], found, path.name)

    def test_the_guide_lists_every_file_and_every_link_works(self):
        guide = (ROOT / "companion-guides" / "UC03-companion-guide.md").read_text(encoding="utf-8")
        for path in UC03.rglob("*.json"):
            self.assertIn(f"`{path.name}`]", guide)
        for path in DOCUMENTS:
            for link, anchor in re.findall(r"\]\(([^)#\s]*)#?([^)\s]*)\)", path.read_text(encoding="utf-8")):
                target = path.parent / link if link else path
                if not link.startswith("http"):
                    self.assertTrue(target.exists(), f"{path.name}: {link}")
                    if anchor:
                        headings = re.findall(r"(?m)^#+ (.+)$", target.read_text(encoding="utf-8"))
                        self.assertIn(anchor, [re.sub(r"[^\w\- ]", "", h.lower()).replace(" ", "-") for h in headings], path.name)

    def test_a_finding_is_not_derived_from_a_report(self):
        """R4 does not allow it, and HAPI refuses the Bundle. HL7's validator does not report it."""
        for name, record in bundle(5).items():
            self.assertFalse([r for r in references(record.get("derivedFrom", [])) if r.startswith("DiagnosticReport/")], name)

    def test_only_the_pediatrician_closes_the_referral(self):
        steps = [("requested", "active"), ("accepted", "active"), ("in-progress", "active"), ("completed", "active"), ("completed", "completed")]
        for number, expected in enumerate(steps, 1):
            records = bundle(number)
            found = tuple(records[k]["status"] for k in ("Task/task-referral-tracking", "ServiceRequest/servicerequest-referral"))
            self.assertEqual(expected, found, f"interaction {number}")

    def test_bundles_hold_the_files(self):
        files = {}
        for path in [*(DATA / "durable").rglob("*.json"), *UC03.rglob("*.json")]:
            content = read(path)
            if content.get("resourceType") and not re.match(r"interaction-0\d-bundle", path.name):
                files.setdefault(key(content), []).append(content)
        for path in [*UC03.rglob("interaction-0?-bundle.json"), *UC03.rglob("bundle-preencounter-records.json")]:
            for entry in read(path)["entry"]:
                name = key(entry["resource"])
                self.assertIn(entry["resource"], files.get(name, []), f"{path.name}: {name} differs from its file")


if __name__ == "__main__":
    unittest.main()
