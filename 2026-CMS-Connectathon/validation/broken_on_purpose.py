#!/usr/bin/env python3
"""Breaks good files on purpose and expects HL7's validator to notice each one.

Usage: python3 broken_on_purpose.py --jar validator_cli.jar --guide ode-ig/fsh-generated/resources
"""
import argparse
import json
import sys
import tempfile
from pathlib import Path
import validate as v

UC07 = "purpose-built/uc07-pediatric-rootcanal/interactions/"
UC08 = "purpose-built/uc08-kidney/interactions/"
CASES = [  # what is wrong, file, how, a word in the complaint
    ("an element that FHIR does not have", UC08 + "interaction-06/interaction-06-bundle.json",
     lambda r: next(e["resource"] for e in r["entry"] if e["resource"]["resourceType"] == "Patient").update(note=[{"text": "x"}]), "note"),
    ("a referral without an identifier (ODE)", UC08 + "interaction-02/interaction-02-bundle.json",
     lambda r: [e["resource"].pop("identifier", None) for e in r["entry"] if e["resource"]["resourceType"] == "ServiceRequest"], "ServiceRequest.identifier"),
    ("a practitioner without a name (US Core)", "durable/practitioners/pract-whitfield.json", lambda r: r.pop("name"), "us-core-practitioner|6.1.0"),
    ("a code that does not exist", "durable/practitioners/pract-watson.json", lambda r: r.update(gender="X"), "gender"),
    ("a LOINC code that does not exist (terminology server)", UC08 + "interaction-05/observation-lab-potassium.json",
     lambda r: r["code"]["coding"][0].update(code="2823-9"), "2823-9"),
    ("a LOINC code with the wrong name (terminology server)", UC08 + "interaction-05/observation-lab-inr.json",
     lambda r: r["code"]["coding"][0].update(display="Sodium"), "Wrong Display Name 'Sodium'"),
    ("a file sent through ARex without its digest (ARex)", UC07 + "interaction-02/arex-entry-pa-periapical.json",
     lambda r: r["content"][0]["attachment"].pop("extension"), "arex-content-entry"),
]

if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("--jar", type=Path); a.add_argument("--guide", type=Path)
    a = a.parse_args()
    missed = 0
    with tempfile.TemporaryDirectory() as t:
        data = Path(t) / "fhir-resources"
        for _, file, change, _ in CASES:
            for folder, broken in (("good", False), ("broken", True)):
                resource = json.loads((v.DATA / file).read_text(encoding="utf-8"))
                if broken:
                    change(resource)
                target = data / folder / file; target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(json.dumps(resource), encoding="utf-8")
        files, _ = v.fhir_files(data)
        v.run(a.jar, a.guide, data, files, Path(t) / "report.json")
        found, missing = v.errors(Path(t) / "report.json", data, files)
    for title, file, _, word in CASES:
        said = lambda folder: [f"{e[1]} {e[2]}" for e in found.get(f"{folder}/{file}", []) if word in e[1] or word in e[2]]
        ok = said("broken") and not said("good")
        missed += not ok
        print(("caught  " if ok else "MISSED  ") + title)
        if not ok:
            print("  it said:", *(f"{e[1]}: {e[2]}" for e in found.get(f"broken/{file}", [])), sep="\n    ")
    print("\n".join(missing) or f"{len(CASES) - missed} of {len(CASES)} deliberate mistakes caught")
    sys.exit(bool(missed or missing))
