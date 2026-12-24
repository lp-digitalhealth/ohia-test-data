#!/usr/bin/env python3
"""Writes the kidney practice's own records from facts.py: one JSON file per table, a list of rows.

Usage: python3 records.py [output folder]     (default: ../uc08-kidney-records)
These are plain records, not FHIR and not 360X: what a practice system keeps in its database. Message 01
(01-request-coded) can be built from them. A column that ends in _id names a row in another file.
"""
import json
import sys
from pathlib import Path
from build import OID, VISIT, at
from facts import *

day = lambda d: f"{d[:4]}-{d[4:6]}-{d[6:]}" if len(d) == 8 else f"{d[:4]}-{d[4:]}"
PATIENT_ID, VISIT_ID = "angela-brooks", "visit-2027-02-02"
SENT = at("2027-02-02 11:00")

def practice(key, p, patient_oid=None, referral_oid=None):
    return {"id": key, "name": p["name"], "oid": p["oid"], "patient_number_oid": patient_oid,
            "referral_number_oid": referral_oid, "street": p["street"], "city": p["city"], "state": p["state"],
            "zip": p["zip"], "phone": p["phone"], "direct_address": p["direct"],
            "practice_type_snomed": p["practice"][0], "practice_type": p["practice"][1]}

def clinician(key, p, practice_id):
    return {"id": key, "practice_id": practice_id, "npi": p["npi"], "prefix": "Dr.", "given_name": p["given"],
            "family_name": p["family"], "suffix": p["suffix"], "specialty_nucc": p["taxonomy"][0], "specialty": p["taxonomy"][1]}

def tables():
    of_patient = lambda table, i, **row: {"id": f"{table}-{i}", "patient_id": PATIENT_ID, "position": i, **row}
    return {
        "practice": [practice("kidney", KIDNEY, KIDNEY_MRN_OID, REFERRAL_OID), practice("northside", DENTAL)],
        "clinician": [clinician("voss", VOSS, "kidney"), clinician("okafor", OKAFOR, "northside")],
        "patient": [{"id": PATIENT_ID, "practice_id": "kidney", "patient_number": PATIENT["kidney_mrn"],
                     "given_name": PATIENT["given"], "family_name": PATIENT["family"], "birth_date": day(PATIENT["birth"]),
                     "sex": PATIENT["sex"], "street": PATIENT["street"], "city": PATIENT["city"], "state": PATIENT["state"],
                     "zip": PATIENT["zip"], "phone": PATIENT["phone"], "language": "en"}],
        "coverage": [of_patient("coverage", i, kind=kind, payer=payer, plan=plan, member_id=MEMBER_ID, relationship="self",
                                payer_number="73288" if kind == "Dental" else "HUMANA",
                                payer_number_type="NIIP" if kind == "Dental" else "XX", payer_number_oid=OID + ".3",
                                valid_from="2027-01-01", valid_to="2027-12-31")
                     for i, (payer, plan, kind) in enumerate(COVERAGE, 1)],
        "problem": [of_patient("problem", i, name=name, icd10=icd, snomed=code and code[0], snomed_name=code and code[1],
                               onset=onset and day(onset)) for i, (name, code, icd, onset) in enumerate(PROBLEMS, 1)],
        "medication": [of_patient("medication", i, name=name, rxnorm=code[0], rxnorm_name=code[1], note=note or None)
                       for i, (name, code, note) in enumerate(MEDICATIONS, 1)],
        "allergy": [of_patient("allergy", 1, name=ALLERGY, none_known=True)],
        "visit": [{"id": VISIT_ID, "patient_id": PATIENT_ID, "clinician_id": "voss", "started_at": VISIT.isoformat()}],
        "document": [{"id": "note-2027-02-02", "visit_id": VISIT_ID, "clinician_id": "voss", "kind": "visit note",
                      "written_at": SENT.isoformat(), "history": HISTORY, "assessment": "\n".join(PRECAUTIONS)}],
        "referral_order": [{"id": REFERRAL_ID, "patient_id": PATIENT_ID, "visit_id": VISIT_ID, "document_id": "note-2027-02-02",
                            "ordered_by_id": "voss", "refer_to_id": "okafor", "ordered_at": SENT.isoformat(),
                            "priority": "urgent", "seen_by": day(SEEN_BY),
                            "title": "oral evaluation before kidney transplant", "reason": REQUEST}],
    }

def build(target):
    target.mkdir(parents=True, exist_ok=True)
    for name, rows in tables().items():
        (target / f"{name}.json").write_text(json.dumps(rows, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

if __name__ == "__main__":
    build(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "uc08-kidney-records")
