#!/usr/bin/env python3
"""Runs HL7's FHIR validator on the files in fhir-resources/ and compares the errors with accepted.json.

Usage: python3 validate.py --jar validator_cli.jar --guide ode-ig/fsh-generated/resources [--folder NAME] [--report FILE]
       python3 validate.py --read FILE [--folder NAME]     reads a report that is already there
       python3 validate.py --folders                       the folders, as JSON: together they hold every file
Ends with 1 on an error that is not in accepted.json, on an accepted error that is gone, and on a file without a result.
"""
import argparse
import collections
import json
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "fhir-resources"
PACKAGES = ["hl7.fhir.us.core#6.1.0", "hl7.fhir.uv.cow#1.0.0-ballot", "hl7.fhir.us.davinci-cdex#2.0.0",
            "hl7.fhir.us.davinci-pas#2.2.1", "hl7.fhir.us.davinci-pdex#2.2.0", "hl7.fhir.us.carin-bb#2.2.0"]
CANNOT_BE_CHECKED = "http://fhir.onyxhealth.io/us/arex/"      # ARex is a draft without a published package
FILE = "http://hl7.org/fhir/StructureDefinition/operationoutcome-file"
MESSAGE_ID = "http://hl7.org/fhir/StructureDefinition/operationoutcome-message-id"
US_CORE = "6.1.0"     # PAS, PDex and CARIN also load 7.0.0, and the validator takes the newest unless a version is named
SERVER_FAILED = "Error from https://tx.fhir.org"
# Below an error, these mean: could not ask. Confirm_5 and _6 are left out: they also report a code outside a value set.
NOT_CONFIRMED = re.compile("terminology_tx_(error|nosvc|binding_noserver|confirm_([123]_cc|4a)$|novalid_(7|9|15)$)"
                           "|error_validating_code_running_without|unable_to_check_if_the_provided_codes_are_in_the_value_set_$", re.I)
NO_CODE_LIST = {"http://www.ada.org/cdt", "urn:ohia:claim-supporting-info-category", "https://uc05.ohia.example.org/fhir/CodeSystem/uc05",
                *(f"https://codesystem.x12.org/005010/{n}" for n in (98, 306, 755, 1322, 1365, 1525))}    # licensed, or our own
RXNORM = "http://www.nlm.nih.gov/research/umls/rxnorm"     # US Core's medication value set asks for an old version; our files name none
NOT_FHIR = {  # CDS Hooks discovery answers, and tables that match ids
    "durable/cds-hooks/cds-hooks-discovery-commercial.json",
    "durable/cds-hooks/cds-hooks-discovery-ctdhp.json",
    "durable/cds-hooks/cds-hooks-discovery-dentaquest.json",
    "durable/cds-hooks/cds-hooks-discovery-florida-blue-e0486.json",
    "durable/cds-hooks/cds-hooks-discovery-ibx.json",
    "purpose-built/uc07-pediatric-rootcanal/interactions/interaction-02/provider-access/crosswalk.json",
    "purpose-built/uc07-pediatric-rootcanal/interactions/interaction-06/crosswalk.json",
}

def fhir_files(data):
    """Every FHIR file, and a complaint for each JSON file that is neither FHIR nor on the list above."""
    files, problems = [], []
    for path in sorted(data.rglob("*.json")):
        name = path.relative_to(data).as_posix()
        if name in NOT_FHIR:
            continue
        try:
            content = json.loads(path.read_text(encoding="utf-8"))
        except ValueError as e:
            problems.append(f"{name}: not JSON: {e}")
            continue
        if isinstance(content, dict) and content.get("resourceType"):
            files.append(name)
        else:
            problems.append(f"{name}: no resourceType. If it is not FHIR, add it to NOT_FHIR")
    return files, problems

def pin(text):
    """Names the version of each US Core profile. As text, so that nothing else in the file changes."""
    return re.sub(r'"(?:profile|targetProfile|baseDefinition)"\s*:\s*(?:\[[^\]]*\]|"[^"]*")',
                  lambda m: re.sub(r'(/us/core/StructureDefinition/[\w-]+)"', rf'\1|{US_CORE}"', m[0]), text)

def pinned_copy(source, target, files):
    for f in files:
        (target / f).parent.mkdir(parents=True, exist_ok=True)
        (target / f).write_text(pin((source / f).read_text(encoding="utf-8")), encoding="utf-8")
    return target

def server_failed(report):
    """What the terminology server did not answer. Most of it is only a warning, so it would pass unnoticed."""
    content = json.loads(report.read_text(encoding="utf-8"))
    for outcome in [e["resource"] for e in content.get("entry", [])] or [content]:
        for i in outcome.get("issue", []):
            text = (i.get("details") or {}).get("text") or i.get("diagnostics") or ""
            if SERVER_FAILED in json.dumps(i) or (i["severity"] not in ("error", "fatal") and NOT_CONFIRMED.match(value(i, MESSAGE_ID) or "")):
                return text or "no text"

def run(jar, guide, data, files, report, attempts=3, wait=60):
    """Runs on copies that name the US Core version. Tries again if there is no report or the terminology server failed on the way: HL7's servers are sometimes away."""
    copies = Path(tempfile.mkdtemp())
    data = pinned_copy(data, copies / data.name, files)
    guide = pinned_copy(guide, copies / "guide", [f.name for f in guide.glob("*.json")])
    command = ["java", "-Xmx6g", "-jar", str(jar), *(str(data / f) for f in files), "-version", "4.0.1", "-ig", str(guide)]
    for package in PACKAGES:
        command += ["-ig", package]
    command += ["-allow-example-urls", "true", "-output", str(report)]
    report.parent.mkdir(parents=True, exist_ok=True)
    report.unlink(missing_ok=True)      # an old report must not pass for a new one
    for attempt in range(1, attempts + 1):
        with open(report.with_suffix(".log"), "w", encoding="utf-8") as log:
            subprocess.run(command, stdout=log, stderr=subprocess.STDOUT)   # its exit code only says that there are errors
        if not report.exists():
            print(f"attempt {attempt} of {attempts}: the validator wrote no report", flush=True)
        elif failure := server_failed(report):
            print(f"attempt {attempt} of {attempts}: the terminology server failed during the run: {failure[:300]}", flush=True)
            report.unlink()                 # its errors would be the server's, not the data's
        else:
            return
        if attempt < attempts:
            time.sleep(wait)
    sys.exit("the end of its log:\n" + report.with_suffix(".log").read_text(encoding="utf-8")[-3000:])

def value(resource, url):
    return next((e.get("valueString") or e.get("valueCode") for e in resource.get("extension", []) if e["url"] == url), None)

def place(expression):
    """Bundle.entry[3].resource/*Claim/x*/.item[0] -> Claim/x.item[0]: which resource in the Bundle, but not which entry."""
    inside = re.search(r".*/\*(\w+/[^*]*)\*/(.*)$", expression)     # the innermost one, for a Bundle in a Bundle
    return inside[1] + inside[2] if inside else expression

def about(text):
    """The message without versions and without the server's list of names, which change. The rest tells one error from another."""
    return re.sub(r"\|[\w.-]+", "", text).split(". Valid display")[0]

def errors(report, data, files):
    """{file: [(message id, place, text)]}, and a complaint for each file without a result, and each profile or code system that is not known."""
    content = json.loads(report.read_text(encoding="utf-8"))
    outcomes = [e["resource"] for e in content["entry"]] if content["resourceType"] == "Bundle" else [content]
    found, complaints = {}, []
    for outcome in outcomes:
        name = value(outcome, FILE).replace("\\", "/").split(data.name + "/", 1)[-1]
        found.setdefault(name, []).extend((value(i, MESSAGE_ID) or "?", place((i.get("expression") or ["?"])[0]),
                        (i.get("details") or {}).get("text") or i.get("diagnostics") or "")
                       for i in outcome.get("issue", []) if i["severity"] in ("error", "fatal"))
        for i in outcome.get("issue", []):      # only a warning for the validator, but the file was not checked against it
            text = (i.get("details") or {}).get("text") or ""
            skipped = re.search(r"Profile reference '([^']+)' has not been checked", text)
            if skipped and not skipped[1].startswith(CANNOT_BE_CHECKED):
                complaints.append(f"{name}: not checked against {skipped[1]}, which the validator cannot find")
            unknown = re.search(r"definition for (?:CodeSystem|the code system) '([^']+)'(?: version '([^']+)')? could not be found", text)
            if unknown and unknown[1] not in NO_CODE_LIST and not (unknown[1] == RXNORM and unknown[2]) and not unknown[1].startswith(CANNOT_BE_CHECKED):
                complaints.append(f"{name}: no code list for {unknown[1]} {unknown[2] or ''}. If the address is right, add it to NO_CODE_LIST")
    return found, sorted(set(complaints)) + [f"{f}: the validator gave no result" for f in files if f not in found]

def folder_of(name):
    """durable, or the use case: purpose-built/uc05-sleep-apnea."""
    parts = name.split("/")
    return "/".join(parts[:2]) if parts[0] == "purpose-built" else parts[0]

def accepted_errors(path):
    """{(file, message id, place, what is wrong): how many}, from groups that each give a reason."""
    counts = collections.Counter()
    for group in json.loads(path.read_text(encoding="utf-8"))["groups"]:
        if group["kind"] not in ("open", "accepted", "planned ODE extension") or not group["reason"]:
            raise ValueError(f"a group in {path.name} needs a kind and a reason")
        for e in group["errors"]:
            counts[e["file"], e["id"], e["place"], e["about"]] += e["count"]
    return counts

def compare(found, accepted):
    """What is new, and what is on the list but no longer there."""
    texts, counts = collections.defaultdict(list), collections.Counter()
    for file, rows in found.items():
        for kind, where, text in rows:
            counts[file, kind, where, about(text)] += 1
            texts[file, kind, where, about(text)].append(text)
    for key in sorted(set(counts) | set(accepted)):
        new = counts[key] - accepted[key]
        if new > 0:
            yield f"NEW ERROR: {key[0]}: {key[2]}: {key[1]}: {new} more than accepted: " + " / ".join(sorted(set(texts[key])))
        elif new < 0:
            yield f"GONE, take it off accepted.json: {key[0]}: {key[2]}: {key[1]}: {-new}: {key[3]}"

if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--jar", type=Path); a.add_argument("--guide", type=Path); a.add_argument("--data", type=Path, default=DATA)
    a.add_argument("--folder"); a.add_argument("--folders", action="store_true")
    a.add_argument("--report", type=Path); a.add_argument("--read", type=Path)
    a = a.parse_args()
    files, problems = fhir_files(a.data)
    if a.folders:
        sys.exit("\n".join(problems)) if problems else print(json.dumps(sorted({folder_of(f) for f in files})))
        sys.exit()
    accepted = accepted_errors(HERE / "accepted.json")
    if a.folder:
        files = [f for f in files if folder_of(f) == a.folder]
        accepted = collections.Counter({k: n for k, n in accepted.items() if folder_of(k[0]) == a.folder})
    if not files:
        sys.exit(f"no files in {a.folder}")
    report = a.read or a.report or Path(tempfile.mkdtemp()) / "report.json"
    if not a.read:
        run(a.jar, a.guide, a.data, files, report)
    elif failure := server_failed(report):
        sys.exit(f"the terminology server failed during that run: {failure[:300]}")
    found, missing = errors(report, a.data, files)
    problems += missing + list(compare(found, accepted))
    print("\n".join(problems))
    total = sum(map(len, found.values()))
    print(f"{len(files)} files, {total} errors, {sum(accepted.values())} on the list, {len(problems)} problem(s)")
    sys.exit(bool(problems))
