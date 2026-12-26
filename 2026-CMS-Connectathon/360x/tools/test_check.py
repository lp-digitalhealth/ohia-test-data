#!/usr/bin/env python3
"""Proves that check.py can fail: breaks one thing at a time and expects the right complaint.

Usage: python3 test_check.py --rules DIR
"""
import argparse
import io
import json
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path
import check

GOOD = check.HERE.parent / "uc08-kidney"

def replace(old, new):
    def change(path):
        data = path.read_bytes()
        assert old in data, f"{old} is not in {path.name}: this test no longer tests anything"
        path.write_bytes(data.replace(old, new))
    return change

def in_package(inside, change):
    def edit(path):
        with zipfile.ZipFile(path) as z:
            files = {n: z.read(n) for n in z.namelist()}
        files = change(files, inside)
        out = io.BytesIO()
        with zipfile.ZipFile(out, "w") as z:
            for n, c in files.items():
                z.writestr(n, c)
        path.write_bytes(out.getvalue())
    return edit

BASE = "IHE_XDM/SUBSET01/"
swap = lambda old, new: lambda files, n: {**files, n: files[n].replace(old, new)}
drop = lambda files, n: {k: v for k, v in files.items() if k != n}
M, D, P = "message.hl7", "document.xml", "package.zip"
CASES = [  # what is broken, folder, file, how, words the complaint must contain
    ("outcome sent as an order", "07-outcome", M, replace(b"OSU^O51^OSU_O51", b"OMG^O19^OMG_O19"), "MSH-9"),
    ("accept with the wrong code", "04-accept", M, replace(b"ORC|OK", b"ORC|SC"), "ORC-1"),
    ("provider named in an accept", "04-accept", M, replace(b"|IP\r", b"|IP|||||||2100000258^Okafor\r"), "ORC-12"),
    ("decline without a reason", "08a-decline", M, replace(b"^Unable to schedule the patient within the time requested", b""), "ORC-16"),
    ("referral id without its authority", "01-request-coded", M, replace(b"REF-2027-008^^2.999.360.8.1.2^ISO", b"REF-2027-008"), "ORC-2"),
    ("appointment without a referral id", "05-appointment-booked", M, replace(b"|REF-2027-008^^2.999.360.8.1.2^ISO", b""), "SCH-26"),
    ("no-show with action A", "08e-no-show", M, replace(b"RGS|1|D", b"RGS|1|A"), "RGS-2"),
    ("rescheduled with a new appointment id", "08c-appointment-rescheduled", M, replace(b"20270204-01", b"20270204-02"), "SCH-2"),
    ("line feeds between segments", "04-accept", M, replace(b"\r", b"\r\n"), "carriage return"),
    ("allergy put in the order", "01-request-coded", M, replace(b"ORC|NW", b"AL1|1|DA|x\rORC|NW"), "clinical document"),
    ("C-CDA section missing its code", "01-request-coded", D, replace(b'<code code="11450-4" codeSystem="2.16.840.1.113883.6.1" displayName="Problem list"/>', b""), "C-CDA:"),
    ("code outside HL7's value set", "01-request-coded", D, replace(b'<code code="57133-1" codeSystem="2.16.840.1.113883.6.1" displayName="Referral note"/>', b'<code code="99999-9" codeSystem="2.16.840.1.113883.6.1" displayName="Referral note"/>'), "99999-9 is not on HL7's list"),
    ("a medication coded by ingredient only", "01-request-coded", D, replace(b'code="1163766"', b'code="32968"'), "32968 is not on HL7's list"),
    ("element out of place", "07-outcome", D, replace(b'<realmCode code="US"/>', b'<wrong/>'), "schema:"),
    ("a practice without its NPI", "01-request-coded", D, replace(b'<id root="2.16.840.1.113883.4.6" extension="2900000219"/>', b""), "own NPI"),
    ("race and ethnicity as if nobody had asked", "01-request-coded", D, replace(b'"ASKU"', b'"NI"'), "asked and declined"),
    ("text note called a Referral Note", "02-request-semi-structured", D, replace(b"10.20.22.1.9", b"10.20.22.1.14"), "entries required"),
    ("a priority code in the note", "01-request-coded", D, replace(b'<statusCode code="active"/><effectiveTime value="20270202"/><author>', b'<statusCode code="active"/><effectiveTime value="20270202"/><priorityCode code="UR" codeSystem="2.16.840.1.113883.5.7"/><author>'), "a priorityCode is present"),
    ("the word urgent in a letter", "03c-request-plain-letter", "letter.txt", replace(b"Please see by 2027-02-16", b"URGENT"), "a priority word is present"),
    ("another date in the order", "01-request-coded", M, replace(b"|20270216", b"|20270217"), "TQ1-8"),
    ("a medication lost", "02-request-semi-structured", D, replace(b"Clopidogrel (Plavix)", b""), "fact missing: Clopidogrel"),
    ("a diagnosis code changed", "01-request-coded", D, replace(b"N18.6", b"N18.5"), "FHIR fixtures"),
    ("a dentist's diagnosis code", "06-interim-result", D, replace(b'nullFlavor="OTH"', b'code="K04.7" codeSystem="2.16.840.1.113883.6.90"'), "ICD-10-CM"),
    ("a CDT code", "07-outcome", D, replace(b"Extraction of tooth #19.", b"Extraction of tooth #19. D9999"), "CDT"),
    ('the word "clearance"', "07-outcome", D, replace(b"Treatment is complete.", b"Clearance. Treatment is complete."), "clearance"),
    ("a fact lost from the letter", "03c-request-plain-letter", "letter.txt", replace(b"No known drug allergies.", b""), "allergies"),
    ("a package that is not a ZIP", "04-accept", P, lambda p: p.write_bytes(b"not a zip"), "cannot be read"),
    ("a file missing from the package", "07-outcome", P, in_package(BASE + "DOC00002.XML", drop), "unexpected files"),
    ("a file changed after packing", "01-request-coded", P, in_package(BASE + "DOC00001.HL7", swap(b"Angela", b"Andrea")), "hash"),
    ("wrong referral id in the metadata", "04-accept", P, in_package(BASE + "METADATA.XML", swap(b"REF-2027-008^", b"REF-2027-009^")), "referral id"),
    ("wrong patient in the metadata", "04-accept", P, in_package(BASE + "METADATA.XML", swap(b"KHC-0061142", b"KHC-0000000")), "patient id"),
]
RECORDS = [  # the practice's own records: file, how, words the complaint must contain
    ("a medication lost from the records", "medication.json", replace(b'"Clopidogrel"', b'"X"'), "fact missing: Clopidogrel"),
    ("a referral for a patient who is not there", "referral_order.json", replace(b'"angela-brooks"', b'"nobody"'), "not there: nobody"),
    ("a prescriber who is not there", "medication.json", replace(b'"prescriber_id": null', b'"prescriber_id": "nobody"'), "not there: nobody"),
    ("a table that is not JSON", "patient.json", lambda p: p.write_bytes(b"{"), "cannot be read"),
    ("a table that is missing", "allergy.json", lambda p: p.unlink(), "missing or unexpected"),
]

PAYER_FACTS = [  # what changes, its text in facts.py before and after, and the same in the order, the note and the records
    ("the dental payer's number", '"73288"', '"99901"', ("73288^", "99901^"), None, ('"73288"', '"99901"')),
    ("the medical payer's number", '"HUMANA"', '"99902"', ("HUMANA^", "99902^"), None, ('"HUMANA"', '"99902"')),
    ("the dental payer's number type", '"NIIP"', '"ZZ"', ("^NIIP|", "^ZZ|"), None, ('"NIIP"', '"ZZ"')),
    ("the medical payer's number type", '"XX"', '"ZZ"', ("^XX|", "^ZZ|"), None, ('"XX"', '"ZZ"')),
    ("the payer number's OID", 'OID + ".3"', 'OID + ".33"', (".8.3&ISO", ".8.33&ISO"), None, ('.8.3"', '.8.33"')),
    ("the start of coverage", '"20270101"', '"20270401"', ("|20270101|", "|20270401|"), ("2027-01-01", "2027-04-01"), ("2027-01-01", "2027-04-01")),
    ("the end of coverage", '"20271231"', '"20271130"', ("|20271231|", "|20271130|"), ("2027-12-31", "2027-11-30"), ("2027-12-31", "2027-11-30")),
    ("the medical payer's name", '("Humana",', '("Zed",', ("|Humana|", "|Zed|"), ("Payer: Humana.", "Payer: Zed."), ('"payer": "Humana"', '"payer": "Zed"')),
    ("the dental payer's name", '"Humana Dental"', '"Zed"', ("|Humana Dental|", "|Zed|"), ("Humana Dental", "Payer: Zed."), ('"Humana Dental"', '"Zed"')),
    ("the medical plan", '"Humana Medicare Advantage"', '"Zed"', ("^Humana Medicare Advantage|", "^Zed|"), ("Humana Medicare Advantage", ": Zed."), ('"Humana Medicare Advantage"', '"Zed"')),
    ("the dental plan", '"Supplemental dental benefit"', '"Zed"', ("^Supplemental dental benefit|", "^Zed|"), ("Supplemental dental benefit", ": Zed."), ('"Supplemental dental benefit"', '"Zed"')),
    ("what the medical plan is for", '"Medical"', '"Zed"', None, ("Medical: ", "Zed: "), ('"Medical"', '"Zed"')),
    ("what the dental plan is for", '"Dental"', '"Zed"', None, ("Dental: ", "Zed: "), ('"Dental"', '"Zed"')),
    ("the member ID", '"H12345678"', '"H99999999"', ("H12345678", "H99999999"), ("H12345678", "H99999999"), ("H12345678", "H99999999")),
]

def stated_once():
    """Changes one payer fact in a copy of facts.py: the new value must be in both requests' orders and notes and in the records, the old one in none."""
    for title, old, new, in_order, in_note, in_records in PAYER_FACTS:
        with tempfile.TemporaryDirectory() as t:
            tools = Path(t) / "tools"
            shutil.copytree(check.HERE, tools, ignore=shutil.ignore_patterns("__pycache__"))
            source = (tools / "facts.py").read_text(encoding="utf-8")
            assert source.count(old) == 1, f"{old} is in facts.py {source.count(old)} times, not once"
            (tools / "facts.py").write_text(source.replace(old, new), encoding="utf-8")
            for script, folder in (("build.py", "messages"), ("records.py", "records")):
                subprocess.run([sys.executable, str(tools / script), str(Path(t) / folder)], check=True)
            texts = [(f"{part} of {folder[:2]}", words, (Path(t) / "messages" / folder / name).read_text(encoding="utf-8"))
                     for folder in ("01-request-coded", "02-request-semi-structured") for part, words, name in (("order", in_order, M), ("note", in_note, D))]
            rows = json.dumps(json.loads((Path(t) / "records/coverage.json").read_text(encoding="utf-8")))
            yield title, [name for name, words, text in (*texts, ("records", in_records, rows))
                          if words and (words[0] in text or words[1] not in text)]

def in_note(old, new):
    """The note's text is encoded, so a plain search does not find it."""
    encoded = lambda text: check.base64.b64encode(text.encode()).decode()
    def change(path):
        data = json.loads(path.read_text(encoding="utf-8"))
        text = check.base64.b64decode(data["content"][0]["attachment"]["data"]).decode()
        assert old in text
        data["content"][0]["attachment"]["data"] = encoded(text.replace(old, new))
        path.write_text(json.dumps(data), encoding="utf-8")
    return change

I2 = "interactions/interaction-02/"
FHIR = [  # what is broken, file, how, words the complaint must contain
    ("a priority in the FHIR referral", I2 + "servicerequest-oral-evaluation-referral.json", replace(b'"intent": "order",', b'"intent": "order", "priority": "urgent",'), "no priority"),
    ("no date in the FHIR task", I2 + "task-oral-evaluation-referral.json", replace(b'"restriction"', b'"_restriction"'), "must state the date"),
    ("another date inside a bundle", "interactions/interaction-05/interaction-05-bundle.json", replace(b'"end": "2027-02-16"', b'"end": "2027-02-17"'), "must state the date"),
    ("the word urgent in the FHIR note", I2 + "documentreference-referral-note.json", in_note("TREATMENT", "TREATMENT - URGENT"), "has a priority word"),
]

if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("--rules", type=Path, required=True)
    rules, missed = check.Rules(a.parse_args().rules), []
    def report(title, words, found):
        ok = any(words in text for text in found)
        print(("caught  " if ok else "MISSED  ") + title + ("" if ok else f"; got {found[:3]}"))
        if not ok:
            missed.append(title)
    assert not list(check.check_all(GOOD, rules)), "the good set must pass before it is broken"
    for title, folder, name, change, words in CASES:
        with tempfile.TemporaryDirectory() as t:
            copy = Path(t) / "set"
            shutil.copytree(GOOD, copy)
            change(copy / folder / name)
            found = [text for where, text in check.check_all(copy, rules, folder)]
        report(title, words, found)
    good = check.HERE.parent / "uc08-kidney-records"
    assert not list(check.check_records(good)), "the good records must pass before they are broken"
    for title, name, change, words in RECORDS:
        with tempfile.TemporaryDirectory() as t:
            copy = Path(t) / "records"
            shutil.copytree(good, copy)
            change(copy / name)
            report(title, words, [text for _, text in check.check_records(copy)])
    fhir = check.FIXTURES / "purpose-built/uc08-kidney"
    assert not list(check.check_fhir(fhir)), "the good FHIR files must pass before they are broken"
    for title, name, change, words in FHIR:
        with tempfile.TemporaryDirectory() as t:
            copy = Path(t) / "fhir"
            shutil.copytree(fhir, copy)
            change(copy / name)
            report(title, words, [text for _, text in check.check_fhir(copy)])
    for title, behind in stated_once():
        report(f"{title} changed in facts.py", "all follow", [f"not changed: {behind}"] if behind else ["all follow"])
    total = len(CASES) + len(RECORDS) + len(FHIR) + len(PAYER_FACTS)
    print(f"{total - len(missed)} of {total} deliberate mistakes caught")
    sys.exit(bool(missed))
