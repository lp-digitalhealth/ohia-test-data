"""Tests of the check itself, without the validator."""
import json
import tempfile
import unittest
from collections import Counter
from pathlib import Path
from unittest import mock
import validate as v

A = ("durable/a.json", "id-1", "Claim.item")

def outcome(file, *issues):
    return {"resource": {"resourceType": "OperationOutcome", "extension": [{"url": v.FILE, "valueString": f"/x/fhir-resources/{file}"}],
            "issue": [{"severity": s, "extension": [{"url": v.MESSAGE_ID, "valueString": i}], "expression": [p], "details": {"text": "t"}}
                      for s, i, p in issues]}}

class Compare(unittest.TestCase):
    found = {A[0]: [(A[1], A[2], "text")]}
    def test_new_error_is_reported(self):
        self.assertIn("NEW ERROR", list(v.compare(self.found, Counter()))[0])
    def test_accepted_error_passes(self):
        self.assertEqual([], list(v.compare(self.found, Counter({A: 1}))))
    def test_one_more_of_an_accepted_error_is_reported(self):
        self.assertIn("1 more", list(v.compare({A[0]: self.found[A[0]] * 2}, Counter({A: 1})))[0])
    def test_accepted_error_that_is_gone_is_reported(self):
        self.assertIn("GONE", list(v.compare({A[0]: []}, Counter({A: 1})))[0])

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
        self.assertEqual([("e", "Claim.item", "t"), ("f", "Claim", "t")], found[A[0]])
    def test_profile_that_was_not_checked_is_reported(self):
        for profile, count in (("http://hl7.org/fhir/us/core/StructureDefinition/no-such", 1), (v.CANNOT_BE_CHECKED + "x", 0)):
            entry = outcome(A[0], ("warning", "w", "Patient"))
            entry["resource"]["issue"][0]["details"]["text"] = f"Profile reference '{profile}' has not been checked because it could not be found"
            self.assertEqual(count, len(self.read(entry, files=[A[0]])[1]))
    def test_same_place_in_a_file_and_in_a_bundle(self):
        self.assertEqual("Claim.item", v.place("Bundle.entry[3].resource/*Claim/c-1*/.item[0]"))
        self.assertEqual("Claim.item", v.place("Bundle.entry[1].resource/*Bundle/b*/.entry[3].resource/*Claim/c-1*/.item[0]"))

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
        for file, _, _ in v.accepted_errors(v.HERE / "accepted.json"):
            self.assertTrue((v.DATA / file).exists(), file)

class NoReport(unittest.TestCase):
    def test_it_tries_again_and_then_fails(self):
        with tempfile.TemporaryDirectory() as t, mock.patch.object(v.subprocess, "run") as run, mock.patch("builtins.print"):
            with self.assertRaises(SystemExit):
                v.run("x.jar", "guide", Path(t), [], Path(t) / "report.json", wait=0)
            self.assertEqual(3, run.call_count)
    def test_a_report_with_a_server_failure_is_not_used(self):
        texts = [v.SERVER_FAILED + "/r4: Error: FHIRsmith is starting.", "fine"]
        with tempfile.TemporaryDirectory() as t, mock.patch("builtins.print"):
            report = Path(t) / "report.json"
            with mock.patch.object(v.subprocess, "run", side_effect=lambda *a, **k: report.write_text(texts.pop(0))) as run:
                v.run("x.jar", "guide", Path(t), [], report, wait=0)
            self.assertEqual((2, "fine"), (run.call_count, report.read_text()))

if __name__ == "__main__":
    unittest.main()
