"""Tests of the check itself, without the validator."""
import json
import subprocess
import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path
from unittest import mock
import validate as v

A = ("durable/a.json", "id-1", "Claim.item[0]", "text")

def outcome(file, *issues):
    return {"resource": {"resourceType": "OperationOutcome", "extension": [{"url": v.FILE, "valueString": f"/x/fhir-resources/{file}"}],
            "issue": [{"severity": s, "extension": [{"url": v.MESSAGE_ID, "valueString": i}], "expression": [p], "details": {"text": "t"}}
                      for s, i, p in issues]}}

class Compare(unittest.TestCase):
    found = {A[0]: [(A[1], A[2], "text")]}
    def test_one_missing_element_does_not_stand_in_for_another(self):
        key = lambda name: (A[0], "min", "Claim.item", f"Claim.item.{name}: minimum required = 1, but only found 0 (from x)")
        found = {A[0]: [("min", "Claim.item", "Claim.item.category: minimum required = 1, but only found 0 (from x|2.2.1)")]}
        self.assertEqual([], list(v.compare(found, Counter({key("category"): 1}))))
        self.assertEqual(2, len(list(v.compare(found, Counter({key("location[x]"): 1})))))
    def test_new_error_is_reported(self):
        self.assertIn("NEW ERROR", list(v.compare(self.found, Counter()))[0])
    def test_accepted_error_passes(self):
        self.assertEqual([], list(v.compare(self.found, Counter({A: 1}))))
    def test_one_more_of_an_accepted_error_is_reported(self):
        self.assertIn("1 more", list(v.compare({A[0]: self.found[A[0]] * 2}, Counter({A: 1})))[0])
    def test_accepted_error_that_is_gone_is_reported(self):
        self.assertIn("GONE", list(v.compare({A[0]: []}, Counter({A: 1})))[0])

    def test_one_wrong_code_does_not_stand_in_for_another(self):
        text = "None of the codings provided are in the value set 'X' (http://x|2.2.1), and a coding from this value set is required) (codes = {})"
        accepted = Counter({(A[0], "id", "Claim.item[0]", v.about(text.format("cdt#D4341"))): 1})
        self.assertEqual([], list(v.compare({A[0]: [("id", "Claim.item[0]", text.format("cdt#D4341"))]}, accepted)))
        self.assertEqual(2, len(list(v.compare({A[0]: [("id", "Claim.item[0]", text.format("icd#Z99.2"))]}, accepted))))
    def test_a_name_list_that_the_server_changes_is_no_new_error(self):
        self.assertEqual(v.about("Wrong Display Name 'a' for x#1. Valid display is 'b'"), v.about("Wrong Display Name 'a' for x#1. Valid display is 'c'"))

class Reading(unittest.TestCase):
    def read(self, *entries, files):
        with tempfile.TemporaryDirectory() as t:
            p = Path(t) / "r.json"; p.write_text(json.dumps({"resourceType": "Bundle", "entry": list(entries)}))
            return v.errors(p, Path("fhir-resources"), files)
    def test_file_without_a_result_is_reported(self):
        _, missing = self.read(outcome("durable/a.json"), files=["durable/a.json", "durable/b.json"])
        self.assertEqual(["durable/b.json: the validator gave no result"], missing)
    def test_errors_count_and_warnings_do_not(self):
        found, _ = self.read(outcome(A[0], ("error", "e", "Claim.item[2]"), ("fatal", "f", "Claim"), ("warning", "w", "Claim")), files=[A[0]])
        self.assertEqual([("e", "Claim.item[2]", "t"), ("f", "Claim", "t")], found[A[0]])
    def test_profile_that_was_not_checked_is_reported(self):
        for profile, count in (("http://hl7.org/fhir/us/core/StructureDefinition/no-such", 1), ("http://fhir.onyxhealth.io/us/arex/StructureDefinition/no-such", 1)):
            entry = outcome(A[0], ("warning", "w", "Patient"))
            entry["resource"]["issue"][0]["details"]["text"] = f"Profile reference '{profile}' has not been checked because it could not be found"
            self.assertEqual(count, len(self.read(entry, files=[A[0]])[1]))
    def test_code_system_without_a_list_is_reported(self):
        for system, count in (("http://hl7.org/fhir/CodeSystem/device-action", 1), ("http://www.ada.org/cdt", 0), ("http://www.ada.org/cdt-x", 1),
                              ("http://x' version '1.0", 1), (v.RXNORM + "' version '09022025", 0), (v.RXNORM, 1)):
            entry = outcome(A[0], ("warning", "UNKNOWN_CODESYSTEM", "Claim"))
            entry["resource"]["issue"][0]["details"]["text"] = f"A definition for CodeSystem '{system}' could not be found, so the code cannot be validated"
            self.assertEqual(count, len(self.read(entry, files=[A[0]])[1]), system)
            entry["resource"]["issue"][0]["details"]["text"] = f"A definition for the code system '{system}' could not be found, so this coding was not checked"
            self.assertEqual(count, len(self.read(entry, files=[A[0]])[1]), system)
    def test_second_result_for_a_file_does_not_replace_the_first(self):
        found, _ = self.read(outcome(A[0], ("error", "e", "Claim")), outcome(A[0]), files=[A[0]])
        self.assertEqual(1, len(found[A[0]]))
    def test_place_in_a_bundle_names_the_resource(self):
        self.assertEqual("Claim.item[0]", v.place("Claim.item[0]"))
        self.assertEqual("Claim/c-1.item[0]", v.place("Bundle.entry[3].resource/*Claim/c-1*/.item[0]"))
        self.assertEqual("Claim/c-1.item[0]", v.place("Bundle.entry[1].resource/*Bundle/b*/.entry[3].resource/*Claim/c-1*/.item[0]"))

class Files(unittest.TestCase):
    def test_every_file_is_checked_or_named(self):
        files, problems = v.fhir_files(v.DATA)
        self.assertEqual([], problems)
        self.assertEqual(len(list(v.DATA.rglob("*.json"))), len(files) + len(v.NOT_FHIR))
    def test_a_stray_file_and_a_broken_one_are_reported(self):
        with tempfile.TemporaryDirectory() as t:
            (Path(t) / "x.json").write_text("{}"); (Path(t) / "y.json").write_text("{")
            self.assertEqual(2, len(v.fhir_files(Path(t))[1]))
    def test_accepted_list_names_real_files(self):
        for file, *_ in v.accepted_errors(v.HERE / "accepted.json"):
            self.assertTrue((v.DATA / file).exists(), file)

class NoReport(unittest.TestCase):
    def test_it_tries_again_and_then_fails(self):
        with tempfile.TemporaryDirectory() as t, mock.patch.object(v.subprocess, "run") as run, mock.patch("builtins.print"):
            with self.assertRaises(SystemExit):
                v.run("x.jar", Path(t), Path(t), [], Path(t) / "report.json", wait=0)
            self.assertEqual(3, run.call_count)
    def test_a_report_with_a_server_failure_is_not_used(self):
        issue = lambda severity, id, text: {"severity": severity, "extension": [{"url": v.MESSAGE_ID, "valueString": id}], "details": {"text": text}}
        report_of = lambda *issues: json.dumps({"resourceType": "OperationOutcome", "issue": list(issues)})
        fine = report_of(issue("error", "Terminology_TX_Confirm_4a", "a wrong code"), issue("warning", "w", "fine"),
                         issue("warning", "Terminology_TX_Confirm_5", "a code outside an extensible value set"))
        for bad in (issue("error", "?", v.SERVER_FAILED + "/r4: Error: FHIRsmith is starting."),
                    issue("warning", "Terminology_TX_Error_CodeableConcept", "Error x validating CodeableConcept"),
                    issue("information", "TERMINOLOGY_TX_NOSVC_BOUND_REQ", "there is no terminology service"),
                    issue("information", "TERMINOLOGY_TX_BINDING_NOSERVER", "no server"),
                    issue("warning", "Terminology_TX_NoValid_15", "absence of a terminology server"),
                    issue("warning", "Terminology_TX_Confirm_1_CC", "Could not confirm")):
            texts = [json.dumps({"resourceType": "Bundle", "entry": [{"resource": json.loads(r)} for r in (fine, report_of(bad))]}), fine]
            with tempfile.TemporaryDirectory() as t, mock.patch("builtins.print"):
                report = Path(t) / "report.json"
                with mock.patch.object(v.subprocess, "run", side_effect=lambda *a, **k: report.write_text(texts.pop(0))) as run:
                    v.run("x.jar", Path(t), Path(t), [], report, wait=0)
                self.assertEqual((2, fine), (run.call_count, report.read_text()))

class WholeCheck(unittest.TestCase):
    """As the build runs it, on a report that is already there."""
    def check(self, *entries):
        with tempfile.TemporaryDirectory() as t:
            data = Path(t) / "fhir-resources"; (data / "durable").mkdir(parents=True)
            (data / A[0]).write_text('{"resourceType": "Claim"}')
            report = Path(t) / "r.json"; report.write_text(json.dumps({"resourceType": "Bundle", "entry": list(entries)}))
            done = subprocess.run([sys.executable, "-B", v.__file__, "--data", data, "--folder", "durable", "--read", report], capture_output=True, text=True)
            return done.returncode, done.stdout + done.stderr
    def test_good_report_passes(self):
        self.assertEqual(0, self.check(outcome(A[0]))[0])
    def test_each_fault_fails_the_build(self):
        unknown = outcome(A[0], ("warning", "UNKNOWN_CODESYSTEM", "Claim"))
        unknown["resource"]["issue"][0]["details"]["text"] = "A definition for CodeSystem 'http://x' could not be found"
        for says, entry in (("NEW ERROR", outcome(A[0], ("error", "e", "Claim"))), ("gave no result", outcome("durable/b.json")),
                            ("no code list", unknown), ("server failed", outcome(A[0], ("information", "TERMINOLOGY_TX_NOSVC_BOUND_REQ", "Claim")))):
            code, said = self.check(entry)
            self.assertEqual(1, code, says); self.assertIn(says, said)

class UsCoreVersion(unittest.TestCase):
    def test_only_us_core_profiles_get_the_version(self):
        us = "http://hl7.org/fhir/us/core/StructureDefinition/"
        text = f'''{{"meta": {{"profile": ["{us}us-core-patient", "http://hl7.org/fhir/us/ode/StructureDefinition/x"]}},
          "baseDefinition" : "{us}us-core-patient", "targetProfile": ["{us}us-core-patient"], "extension": [{{"url": "{us}us-core-race", "valueDecimal": 1.50}}]}}'''
        self.assertEqual(text.replace('us-core-patient"', f'us-core-patient|{v.US_CORE}"'), v.pin(text))
    def test_the_validator_gets_the_pinned_copies(self):
        with tempfile.TemporaryDirectory() as t, mock.patch("builtins.print"):
            data, guide, report, seen = Path(t) / "fhir-resources", Path(t) / "guide", Path(t) / "report.json", []
            data.mkdir(); guide.mkdir()
            for f in (data / "a.json", guide / "g.json"):
                f.write_text('{"profile": ["http://hl7.org/fhir/us/core/StructureDefinition/us-core-patient"]}')
            def java(command, **_):
                seen.extend((Path(command[4]).read_text(), next(Path(command[command.index("-ig") + 1]).glob("*.json")).read_text()))
                report.write_text('{"resourceType": "OperationOutcome"}')
            with mock.patch.object(v.subprocess, "run", side_effect=java):
                v.run("x.jar", guide, data, ["a.json"], report)
            self.assertTrue(all("|6.1.0" in s for s in seen) and len(seen) == 2)

class ArexFiles(unittest.TestCase):
    def test_each_names_its_profile(self):      # without one, the validator says nothing
        seen = 0
        for path in v.DATA.rglob("*.json"):
            content = json.loads(path.read_text(encoding="utf-8"))
            entries = [e.get("resource", {}) for e in content.get("entry", [])] if isinstance(content, dict) and content.get("resourceType") == "Bundle" else [content]
            for r in entries:
                if isinstance(r, dict) and str(r.get("id", "")).startswith("arex-"):
                    seen += 1
                    with self.subTest(file=path.name, id=r["id"]):
                        self.assertTrue(any(p.startswith("http://fhir.onyxhealth.io/us/arex/") for p in r.get("meta", {}).get("profile", [])))
        self.assertGreater(seen, 0)

if __name__ == "__main__":
    unittest.main()
