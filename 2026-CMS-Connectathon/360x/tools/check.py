#!/usr/bin/env python3
"""Checks the 360X messages. Exit code 1 if anything is wrong.

Usage: python3 check.py [folder] [--rules DIR]
Needs lxml. The rules folder holds HL7's C-CDA R2.1 schematron and CDA schema; get_rules.sh fetches them.
Without --rules the C-CDA checks fail: they are never skipped silently.
"""
import argparse, base64, hashlib, io, json, re, sys, tempfile, zipfile
from datetime import datetime
from pathlib import Path
from lxml import etree, isoschematron
import build, facts, records

HERE = Path(__file__).resolve().parent
FIXTURES = HERE.parent.parent / "fhir-resources"
NS = {"c": "urn:hl7-org:v3", "rim": "urn:oasis:names:tc:ebxml-regrep:xsd:rim:3.0"}
REFERRAL = f"{facts.REFERRAL_ID}^^{facts.REFERRAL_OID}^ISO"

# From the 360X specification: message type, ORC-1, ORC-5, ORC-12 present, ORC-16 present, sender.
STATUS = {"04-accept": ("OK", "IP", False, False, "2"), "06-interim-result": ("SC", "A", False, False, "2"),
          "07-outcome": ("SC", "CM", False, False, "2"), "08a-decline": ("UA", "CA", False, True, "2"),
          "08b-decline-after-accept": ("UA", "CA", False, True, "2"), "08f-cancel-request": ("CA", "CA", True, True, "1"),
          "08g-cancel-confirmed": ("CR", "CA", False, False, "2")}
APPOINTMENT = {"05-appointment-booked": ("S12", "A"), "08c-appointment-rescheduled": ("S13", "U"),
               "08d-appointment-cancelled": ("S15", "D"), "08e-no-show": ("S26", "D")}
REQUEST = ["01-request-coded", "02-request-semi-structured", "03a-request-text-in-ccda", "03b-request-pdf-in-ccda", "03c-request-plain-letter"]
# folder: C-CDA document template
DOCUMENT = {"01-request-coded": "14", "02-request-semi-structured": "9", "03a-request-text-in-ccda": "10",
            "03b-request-pdf-in-ccda": "10", "06-interim-result": "4", "07-outcome": "4"}
# HL7's schematron checks that a code is there, not that it is on the right list. These lists are looked up here:
# list id in voc.xml, and where in the document its codes are.
ENTRY = "//c:*[c:templateId/@root='2.16.840.1.113883.10.20.22.4.%s']/"
VALUE_SETS = [
    ("2.16.840.1.113883.1.11.20.2.3", "/c:ClinicalDocument[c:templateId/@root='2.16.840.1.113883.10.20.22.1.14']/c:code"),
    ("2.16.840.1.113883.11.20.9.31", "/c:ClinicalDocument[c:templateId/@root='2.16.840.1.113883.10.20.22.1.4']/c:code"),
    ("2.16.840.1.113883.11.20.8.1", "/c:ClinicalDocument[c:templateId/@root='2.16.840.1.113883.10.20.22.1.9']/c:code"),
    ("2.16.840.1.113883.1.11.1", "//c:administrativeGenderCode"),
    ("2.16.840.1.113883.11.20.9.56", ENTRY % "140" + "c:code"),
    ("2.16.840.1.113883.1.11.16866", ENTRY % "140" + "c:priorityCode"),
    ("2.16.840.1.113883.3.88.12.3221.7.2", ENTRY % "4" + "c:code"),
    ("2.16.840.1.113883.3.88.12.3221.7.4", ENTRY % "4" + "c:value"),
    ("2.16.840.1.113883.3.88.12.3221.6.2", ENTRY % "7" + "c:value"),
    ("2.16.840.1.113762.1.4.1010.4", "//c:manufacturedMaterial/c:code"),
]
squash = lambda t: re.sub(r"\s+", " ", t).strip()


class Rules:
    """HL7's published C-CDA rules, run as published."""
    def __init__(self, folder):
        self.schema = etree.XMLSchema(etree.parse(str(folder / "schema/extensions/SDTC/infrastructure/cda/CDA_SDTC.xsd")))
        # The rules look codes up in voc.xml by a relative name; name the file in full so that it is found.
        voc = (folder / "voc.xml").resolve()
        text = (folder / "ccda.sch").read_text(encoding="utf-8").replace("document('voc.xml')", f"document('{voc.as_uri()}')")
        # HL7's file has a few empty patterns, which lxml's own pre-check refuses; they do no harm.
        self.schematron = isoschematron.Schematron(etree.fromstring(text.encode("utf-8")), phase="errors",
                                                   store_report=True, validate_schema=False)
        wanted, self.lists = {v for v, _ in VALUE_SETS}, {}
        for _, system in etree.iterparse(str(voc), tag="{*}system", huge_tree=True):
            if system.get("valueSetOid") in wanted:
                self.lists[system.get("valueSetOid")] = {c.get("value") for c in system}
            system.clear()
        assert set(self.lists) == wanted, f"lists missing from voc.xml: {wanted - set(self.lists)}"

    def errors(self, tree):
        if not self.schema.validate(tree):
            yield from (f"schema: line {e.line}: {e.message[:300]}" for e in self.schema.error_log)
        self.schematron.validate(tree)
        for failed in self.schematron.validation_report.iter("{http://purl.oclc.org/dsdl/svrl}failed-assert"):
            yield "C-CDA: " + squash("".join(failed.itertext()))[:300]
        for value_set, where in VALUE_SETS:
            for value in tree.getroottree().xpath(where + "/@code", namespaces=NS):
                if value not in self.lists[value_set]:
                    yield f"code {value} is not on HL7's list {value_set}"


def parse(message):
    """{segment name: [fields, ...]}; fields[n] is field n of the segment."""
    text = message.decode("ascii")
    segments = {}
    for line in filter(None, text.split("\r")):
        f = line.split("|")
        if f[0] == "MSH":
            f.insert(1, "|")
        segments.setdefault(f[0], []).append(f)
    return segments

def field(s, name, n):
    f = s.get(name, [[]])[0]
    return f[n] if n < len(f) else ""

def check_message(folder, raw):
    if b"\n" in raw or not raw.endswith(b"\r"):
        yield "segments must end with a carriage return and nothing else"
        return
    s = parse(raw)
    want = lambda ok, text: None if ok else text
    sender = "2" if folder in APPOINTMENT else STATUS[folder][4] if folder in STATUS else "1"
    kind = "OMG^O19^OMG_O19" if folder in REQUEST else "OSU^O51^OSU_O51" if folder in STATUS else f"SIU^{APPOINTMENT[folder][0]}^SIU_S12"
    provider = field(s, "ORC", 12)
    out = [
        want(field(s, "MSH", 9) == kind, f"MSH-9 is {field(s, 'MSH', 9)}, expected {kind}"),
        want(field(s, "MSH", 4).endswith(f"^{facts.OID}.{sender}^ISO"), "MSH-4 names the wrong sender"),
        want(re.fullmatch(r"\d{14}\+0000", field(s, "MSH", 7)), "MSH-7 must be a UTC time"),
        want(field(s, "MSH", 10), "MSH-10 is empty"),
        want((field(s, "MSH", 12), field(s, "MSH", 15), field(s, "MSH", 16), field(s, "MSH", 21)) == ("2.5.1", "NE", "NE", "360X"),
             "MSH-12, 15, 16 or 21 is wrong"),
        want(field(s, "PID", 1) == "1" and len(s.get("PID", [])) == 1, "exactly one PID, numbered 1, is needed"),
        want(field(s, "PID", 3).startswith(f"{facts.PATIENT['kidney_mrn']}^^^&{facts.KIDNEY_MRN_OID}&ISO^MR"),
             "PID-3 must start with the referring practice's patient number"),
        want(field(s, "PID", 5) == "Brooks^Angela^^^^^L", "PID-5 is wrong"),
        want(field(s, "PID", 8) == "F", "PID-8 is wrong"),
        want("AL1" not in s and "DG1" not in s, "allergies and diagnoses belong in the clinical document"),
    ]
    if folder in APPOINTMENT:
        event, action = APPOINTMENT[folder]
        out += [
            want(field(s, "SCH", 2) == f"NS-APT-20270204-01^^{facts.APPOINTMENT_OID}^ISO", "SCH-2 must be the same appointment id in every message"),
            want(field(s, "SCH", 6) == "57133-1^^LN^^^^^^^^^^^2.16.840.1.113883.6.1", "SCH-6 is wrong"),
            want(field(s, "SCH", 16) and field(s, "SCH", 20), "SCH-16 and SCH-20 are required"),
            want(field(s, "SCH", 26) == REFERRAL, "SCH-26 must be the referral id"),
            want(re.fullmatch(r"\d{14}\+0000", field(s, "TQ1", 7)), "TQ1-7 must be the appointment time"),
            want(field(s, "RGS", 1) == "1" and field(s, "RGS", 2) == action, f"RGS-2 must be {action}"),
            want(field(s, "AIP", 2) == action, "AIP-2 must equal RGS-2"),
            want("ORC" not in s, "an appointment message has no ORC"),
        ]
    else:
        out.append(want(field(s, "ORC", 2) == REFERRAL, "ORC-2 must be the referral id with its authority"))
    if folder in STATUS:
        control, state, has_provider, has_reason, _ = STATUS[folder]
        out += [
            want((field(s, "ORC", 1), field(s, "ORC", 5)) == (control, state), f"ORC-1 and ORC-5 must be {control} and {state}"),
            want(bool(provider) == has_provider, "ORC-12 must be " + ("present" if has_provider else "empty")),
            want(bool(field(s, "ORC", 16)) == has_reason, "ORC-16 must be " + ("present" if has_reason else "empty")),
        ]
    if folder in REQUEST:
        out += [
            want(field(s, "ORC", 1) == "NW", "ORC-1 must be NW"),
            want(provider.startswith(facts.VOSS["npi"] + "^Voss^Helen"), "ORC-12 must be the referring provider"),
            want(field(s, "OBR", 2) == REFERRAL and field(s, "OBR", 16) == provider, "OBR-2 and OBR-16 must equal ORC-2 and ORC-12"),
            want(field(s, "OBR", 4).startswith("57133-1^"), "OBR-4 must be 57133-1"),
            want(field(s, "OBR", 31) == "^" + facts.REQUEST, "OBR-31 must hold the reason for referral"),
            want(field(s, "TQ1", 8) == facts.SEEN_BY and not field(s, "TQ1", 9), "TQ1-8 must be the date to be seen by, without a priority flag"),
            want([f[36] for f in s.get("IN1", []) if len(f) > 36] == [facts.MEMBER_ID] * 2, "both insurance plans must carry the member id"),
        ]
    yield from filter(None, out)

def document_text(tree):
    """What a reader of the document would see, and the attached letter if it is unstructured."""
    body = tree.find("c:component/c:nonXMLBody/c:text", NS)
    if body is None:
        return squash(" ".join(" ".join(t.itertext()) for t in tree.iterfind(".//c:section/c:text", NS)))
    content = base64.b64decode(body.text)
    return pdf_text(content) if body.get("mediaType") == "application/pdf" else squash(content.decode())

def pdf_text(content):
    lines = re.findall(rb"^\((.*)\) Tj T\*$", content, re.M)
    return squash(" ".join(re.sub(r"\\(.)", r"\1", l.decode()) for l in lines))

def request_facts():
    yield facts.REQUEST
    yield facts.HISTORY
    yield facts.ALLERGY
    yield facts.MEMBER_ID
    yield from facts.PRECAUTIONS
    yield from (p[0] for p in facts.PROBLEMS)
    for name, _, note in facts.MEDICATIONS:
        yield f"{name} ({note})" if note else name
    for payer, plan, *_ in facts.COVERAGE:
        yield payer
        yield plan

PRIORITY_WORD = re.compile(r"\b(urgent|asap|stat)\b", re.I)

def resources(node):
    """Every resource in a file, also inside a bundle."""
    if isinstance(node, dict):
        if "resourceType" in node:
            yield node
        node = list(node.values())
    if isinstance(node, list):
        for child in node:
            yield from resources(child)

def check_fhir(place=FIXTURES / "purpose-built/uc08-kidney"):
    """The FHIR form of the same referral states the same date, and no priority, in every file."""
    dates = {"ServiceRequest": lambda r: r.get("occurrencePeriod"), "Task": lambda r: r.get("restriction", {}).get("period")}
    found = 0
    for path in sorted(place.rglob("*.json")):
        for r in resources(json.loads(path.read_text(encoding="utf-8"))):
            named = facts.REFERRAL_ID in [i.get("value") for i in r.get("identifier", []) if isinstance(i, dict)]
            if named and r["resourceType"] in dates and "referral" in r.get("id", ""):
                found += 1
                if ((dates[r["resourceType"]](r) or {}).get("end") or "").replace("-", "") != facts.SEEN_BY or "priority" in r:
                    yield path.name, f"{r['resourceType']} {r['id']} must state the date to be seen by, and no priority"
            if r["resourceType"] == "DocumentReference":
                for content in r.get("content", []):
                    attachment = content.get("attachment", {})
                    if attachment.get("contentType", "").startswith("text/") and PRIORITY_WORD.search(base64.b64decode(attachment.get("data", "")).decode()):
                        yield path.name, f"the text of {r['id']} has a priority word: a referral states a date"
    if not found:
        yield "uc08-kidney", "no FHIR referral was found to compare with"

def check_facts(folder, text):
    wanted = request_facts() if folder in REQUEST else facts.FINDINGS + [facts.ALLERGY] + (
        facts.OUTCOME + [t for _, t in facts.TREATMENT] if folder == "07-outcome" else facts.PLAN + facts.QUESTIONS + [facts.EXAM])
    yield from (f"fact missing: {w}" for w in wanted if w not in text)
    if re.search(r"\bD\d{4}\b", text):
        yield "a CDT code is present"
    if "clearance" in text.lower():
        yield 'the word "clearance" is present'
    if PRIORITY_WORD.search(text):
        yield "a priority word is present: a referral states a date"

def check_document(folder, tree, rules):
    template = f"2.16.840.1.113883.10.20.22.1.{DOCUMENT[folder]}"
    if not tree.xpath("c:templateId[@root=$t and @extension='2015-08-01']", t=template, namespaces=NS):
        yield f"the document template must be {template}"
    ids = tree.xpath("c:recordTarget/c:patientRole/c:id[@root=$r]/@extension", r=facts.KIDNEY_MRN_OID, namespaces=NS)
    if ids != [facts.PATIENT["kidney_mrn"]]:
        yield "the patient number is wrong"
    writer = facts.DENTAL if DOCUMENT[folder] == "4" else facts.KIDNEY
    numbers = tree.xpath("c:author/c:assignedAuthor/c:representedOrganization/c:id[@root=$r]/@extension", r=build.NPI, namespaces=NS)
    if numbers != [writer["npi"]]:
        yield "the practice's own NPI is wrong or missing"
    asked = tree.xpath("//c:raceCode/@nullFlavor | //c:ethnicGroupCode/@nullFlavor", namespaces=NS)
    if asked != ["NI" if writer is facts.DENTAL else facts.BACKGROUND] * 2:
        yield "race and ethnicity must say that the patient was asked and declined"
    if DOCUMENT[folder] != "10":
        where = "c:inFulfillmentOf/c:order" if DOCUMENT[folder] == "4" else ".//c:act[c:templateId/@root='2.16.840.1.113883.10.20.22.4.140']"
        if tree.xpath(f"{where}/c:id[@root=$r]/@extension", r=facts.REFERRAL_OID, namespaces=NS) != [facts.REFERRAL_ID]:
            yield "the referral id is missing from the document"
    codes = lambda oid: sorted(tree.xpath("//@code[../@codeSystem=$s]", s=oid, namespaces=NS))
    entries = len(tree.xpath("//c:entry", namespaces=NS))
    if folder == "01-request-coded":
        conditions = [json.loads(p.read_text()) for p in (FIXTURES / "purpose-built/uc08-kidney/base/conditions").glob("*.json")]
        if codes(build.ICD10) != sorted(c["code"]["coding"][0]["code"] for c in conditions):
            yield "the diagnosis codes differ from the FHIR fixtures"
        if len([x for x in tree.xpath("//c:manufacturedMaterial/c:code/@code", namespaces=NS)]) != len(facts.MEDICATIONS):
            yield "every medication must be coded"
    elif codes(build.ICD10):
        yield "only the coded request may carry ICD-10-CM codes"
    if folder == "02-request-semi-structured" and entries != 1:
        yield "the semi-structured note may hold one entry only, the referral id"
    if tree.xpath("//c:priorityCode", namespaces=NS):
        yield "a priorityCode is present: a referral states a date"
    yield from check_facts(folder, document_text(tree))
    yield from rules.errors(tree) if rules else ["C-CDA rules not available: run get_rules.sh and pass --rules"]

def check_package(folder, place):
    with zipfile.ZipFile(place / "package.zip") as z:
        if z.testzip():
            yield "the package is damaged"
        files = {n: z.read(n) for n in z.namelist()}
    base = "IHE_XDM/SUBSET01/"
    loose = {base + "DOC00001.HL7": "message.hl7"}
    if (place / "document.xml").exists():
        loose[base + "DOC00002.XML"] = "document.xml"
    if set(files) != {"README.TXT", "INDEX.HTM", base + "METADATA.XML", *loose}:
        yield f"unexpected files in the package: {sorted(files)}"
        return
    if any(part and not re.fullmatch(r"[A-Z0-9_]{1,8}(\.[A-Z0-9_]{1,3})?", part) for n in files for part in n.split("/")):
        yield "file names must be upper case, eight characters and a three-character extension"
    for inside, outside in loose.items():
        if files[inside] != (place / outside).read_bytes():
            yield f"{inside} differs from {outside}"
    meta = etree.fromstring(files[base + "METADATA.XML"])
    slot = lambda e, n: e.xpath("rim:Slot[@name=$n]/rim:ValueList/rim:Value/text()", n=n, namespaces=NS)
    outer = lambda e, kind: e.xpath(f"rim:ExternalIdentifier[rim:Name/rim:LocalizedString/@value=$k]/@value", k=kind, namespaces=NS)
    node = lambda e, scheme: e.xpath("rim:Classification[@classificationScheme=$s]/@nodeRepresentation", s="urn:uuid:" + scheme, namespaces=NS)
    entries, sets = meta.findall(".//rim:ExtrinsicObject", NS), meta.findall(".//rim:RegistryPackage", NS)
    if len(sets) != 1 or len(entries) != len(loose):
        yield "there must be one submission set and one entry for each document"
        return
    referral = [f"{facts.REFERRAL_ID}^^^&{facts.REFERRAL_OID}&ISO^urn:ihe:iti:xds:2013:referral"]
    from_kidney = folder in REQUEST or folder == "08f-cancel-request"
    kidney_id = [f"{facts.PATIENT['kidney_mrn']}^^^&{facts.KIDNEY_MRN_OID}&ISO"]
    for e in entries:
        uri = (slot(e, "URI") or [""])[0]
        content = files.get(base + uri)
        if content is None:
            yield f"the metadata names a file that is not there: {uri}"
            continue
        if slot(e, "size") != [str(len(content))] or slot(e, "hash") != [hashlib.sha1(content).hexdigest()]:
            yield f"{uri}: size or hash does not match the file"
        if slot(e, "urn:ihe:iti:xds:2013:referenceIdList") != referral:
            yield f"{uri}: wrong referral id"
        if (slot(e, "sourcePatientId") if from_kidney else outer(e, "XDSDocumentEntry.patientId")) != kidney_id:
            yield f"{uri}: wrong patient id"
        if uri.endswith(".HL7"):
            kind = field(parse(content), "MSH", 9).split("^")
            event = "S12" if kind[0] == "SIU" else kind[1]
            expected = ([kind[0]], [kind[2]], [f"urn:ihe:pcc:360x:hl7:{kind[0]}:{event}:2017"])
            mime = "x-application/hl7-v2+er7"
            created = field(parse(content), "MSH", 7)[:14]
        else:
            tree = etree.fromstring(content)
            document_code = tree.find("c:code", NS).get("code")
            body = "nonXMLBody" if DOCUMENT[folder] == "10" else "structuredBody"
            expected, mime = ([document_code], [document_code], [f"urn:hl7-org:sdwg:ccda-{body}:2.1"]), "text/xml"
            created = datetime.strptime(tree.find("c:effectiveTime", NS).get("value"), "%Y%m%d%H%M%S%z").astimezone(build.timezone.utc).strftime("%Y%m%d%H%M%S")
        got = (node(e, "41a5887f-8865-4c09-adf7-e362475b143a"), node(e, "f0306f51-975f-434e-a61c-c59651d33983"), node(e, "a09d5840-386c-46f2-b5ad-9c3699a4309d"))
        if got != expected or e.get("mimeType") != mime:
            yield f"{uri}: class, type, format or MIME type is wrong"
        if slot(e, "creationTime") != [created]:
            yield f"{uri}: creation time does not match the document"
    s = sets[0]
    if slot(s, "urn:ihe:iti:xds:2013:referenceIdList") != referral or node(s, "aa543740-bdda-424e-8c96-df4873be8500") != ["57133-1"]:
        yield "submission set: wrong referral id or content type"
    if not from_kidney and outer(s, "XDSSubmissionSet.patientId") != kidney_id:
        yield "submission set: wrong patient id"
    if outer(s, "XDSSubmissionSet.sourceId") != [facts.OID + (".1" if from_kidney else ".2")]:
        yield "submission set: wrong sender"
    linked = {a.get("targetObject") for a in meta.findall(".//rim:Association", NS) if a.get("sourceObject") == s.get("id")}
    if linked != {e.get("id") for e in entries}:
        yield "the submission set does not link to every document"

def check_all(folder, rules, only=None):
    """Every problem found, as (folder, text). With `only`, looks inside that one folder."""
    known = [*REQUEST, *STATUS, *APPOINTMENT]
    present = sorted(p.name for p in folder.iterdir() if p.is_dir())
    if present != sorted(known):
        yield "", f"folders differ from the expected set: {sorted(set(present) ^ set(known))}"
    for name in (n for n in sorted(known) if (folder / n).is_dir() and only in (None, n)):
        place = folder / name
        try:
            raw = (place / "message.hl7").read_bytes()
            yield from ((name, "message.hl7: " + e) for e in check_message(name, raw))
            if name in DOCUMENT:
                yield from ((name, "document.xml: " + e) for e in check_document(name, etree.parse(str(place / "document.xml")).getroot(), rules))
            if name == "03c-request-plain-letter":
                yield from ((name, "letter.txt: " + e) for e in check_facts(name, squash((place / "letter.txt").read_text())))
            else:
                yield from ((name, "package.zip: " + e) for e in check_package(name, place))
        except Exception as e:                       # a file that cannot be read is a finding, not a crash
            yield name, f"cannot be read: {type(e).__name__}: {e}"

def check_uc01():
    """The older single message for UC01: the order only, no clinical document."""
    name = "OMG_O19-dental-referral-request.hl7"
    s = parse((HERE.parent.parent / "hl7v2/uc01-medical-to-dental/interaction-01" / name).read_bytes())
    ok = (list(s) == ["MSH", "PID", "ORC", "TQ1", "OBR"] and field(s, "MSH", 9) == "OMG^O19^OMG_O19" and field(s, "MSH", 21) == "360X"
          and field(s, "ORC", 1) == "NW" and field(s, "ORC", 2) == field(s, "OBR", 2) != "" and field(s, "ORC", 12) == field(s, "OBR", 16) != ""
          and field(s, "OBR", 4).startswith("57133-1^") and field(s, "OBR", 31).startswith("^") and field(s, "TQ1", 8))
    if not ok:
        yield "hl7v2/uc01", f"{name} does not follow 360X"

def check_reproducible(folder):
    with tempfile.TemporaryDirectory() as t:
        build.build(Path(t))
        ours = {p.relative_to(folder): p.read_bytes() for p in folder.rglob("*") if p.is_file()}
        fresh = {p.relative_to(t): p.read_bytes() for p in Path(t).rglob("*") if p.is_file()}
    for p in sorted(set(ours) | set(fresh)):
        if ours.get(p) != fresh.get(p) and p.name != "README.md":
            yield str(p.parent), f"{p.name}: differs from what build.py writes"

def check_records(folder):
    """The practice's own records: as written by records.py, every fact of the request, and no broken link."""
    try:
        tables = {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in folder.glob("*.json")}
    except ValueError as e:
        yield folder.name, f"cannot be read: {e}"
        return
    if tables != records.tables():
        yield folder.name, "differs from what records.py writes"
    if set(tables) != set(records.tables()):
        yield folder.name, f"tables missing or unexpected: {sorted(set(tables) ^ set(records.tables()))}"
        return
    ids = {row["id"] for rows in tables.values() for row in rows}
    text = squash(" ".join(str(v) for rows in tables.values() for row in rows for v in row.values()))
    for name, rows in tables.items():
        for row in rows:
            for column, value in row.items():
                if column.endswith("_id") and column != "member_id" and value is not None and value not in ids:
                    yield folder.name, f"{name}.{column} names a row that is not there: {value}"
    wanted = [facts.REQUEST, facts.HISTORY, facts.ALLERGY, facts.MEMBER_ID, facts.REFERRAL_ID, facts.VOSS["npi"],
              facts.PATIENT["kidney_mrn"], *facts.PRECAUTIONS, *(p[0] for p in facts.PROBLEMS), *(p[2] for p in facts.PROBLEMS),
              *(m[0] for m in facts.MEDICATIONS), *(plan for _, plan, *_ in facts.COVERAGE)]
    yield from ((folder.name, f"fact missing: {w}") for w in wanted if w not in text)

if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("folder", nargs="?", type=Path, default=HERE.parent / "uc08-kidney")
    a.add_argument("--rules", type=Path)
    a = a.parse_args()
    problems = [*check_all(a.folder, Rules(a.rules) if a.rules else None), *check_reproducible(a.folder), *check_uc01(), *check_fhir(),
                *check_records(HERE.parent / "uc08-kidney-records")]
    for where, text in problems:
        print(f"{where}: {text}")
    print(f"{len(problems)} problem(s) in {len(REQUEST) + len(STATUS) + len(APPOINTMENT)} messages")
    sys.exit(bool(problems))
