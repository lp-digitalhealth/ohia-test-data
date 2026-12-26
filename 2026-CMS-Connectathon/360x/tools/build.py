#!/usr/bin/env python3
"""Builds the 360X messages for the kidney referral from facts.py. Standard library only.

Usage: python3 build.py [output folder]     (default: ../uc08-kidney)
The result is the same, byte for byte, on every run.
"""
import base64
import hashlib
import io
import sys
import uuid
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from xml.sax.saxutils import escape
from zoneinfo import ZoneInfo
from facts import *

LOCAL = ZoneInfo("America/New_York")
LOINC, SNOMED, ICD10, RXNORM = ("2.16.840.1.113883.6.1", "2.16.840.1.113883.6.96",
                                "2.16.840.1.113883.6.90", "2.16.840.1.113883.6.88")
NPI = "2.16.840.1.113883.4.6"
uid = lambda name: str(uuid.uuid5(uuid.NAMESPACE_URL, "https://ohia.example.org/360x/uc08/" + name))
oid = lambda name: "2.25." + str(uuid.UUID(uid(name)).int)
at = lambda text: datetime.strptime(text, "%Y-%m-%d %H:%M").replace(tzinfo=LOCAL)
utc = lambda t: t.astimezone(timezone.utc).strftime("%Y%m%d%H%M%S")
cda_time = lambda t: t.strftime("%Y%m%d%H%M%S%z")

# ---------------------------------------------------------------- HL7 v2

def v2(text):
    for a, b in (("\\", "\\E\\"), ("|", "\\F\\"), ("^", "\\S\\"), ("&", "\\T\\"), ("~", "\\R\\")):
        text = text.replace(a, b)
    return text

def segment(name, **fields):
    """segment('ORC', f1='NW', f2='...'): fields by number, trailing blanks dropped."""
    numbers = {int(k[1:]): v for k, v in fields.items() if v}
    return "|".join([name] + [numbers.get(i, "") for i in range(1, max(numbers) + 1)])

REFERRAL_EI = f"{REFERRAL_ID}^^{REFERRAL_OID}^ISO"
SERVICE = f"57133-1^Referral note^LN^^^^^^^^^^^{LOINC}"
SERVICE_NO_TEXT = f"57133-1^^LN^^^^^^^^^^^{LOINC}"

def provider(p):
    return f"{p['npi']}^{p['family']}^{p['given']}^^^Dr.^^^&{NPI}&ISO^L^^^NPI"

def msh(sender, receiver, when, kind, control):
    party = lambda o: f"{v2(o['name'])}^{o['oid']}^ISO"
    return "|".join(["MSH", "^~\\&", "", party(sender), "", party(receiver), utc(when) + "+0000", "",
                     kind, control, "P", "2.5.1", "", "", "NE", "NE", "", "", "", "", "360X"])

def pid(both_ids):
    ids = f"{PATIENT['kidney_mrn']}^^^&{KIDNEY_MRN_OID}&ISO^MR"
    if both_ids:
        ids += f"~{PATIENT['dental_mrn']}^^^&{DENTAL_MRN_OID}&ISO^MR"
    return segment("PID", f1="1", f3=ids, f5=f"{PATIENT['family']}^{PATIENT['given']}^^^^^L",
                   f7=PATIENT["birth"], f8=PATIENT["sex"],
                   f11=f"{PATIENT['street']}^^{PATIENT['city']}^{PATIENT['state']}^{PATIENT['zip']}^USA^H",
                   f13=f"^PRN^PH^^1^{PATIENT['phone'][:3]}^{PATIENT['phone'][4:].replace('-', '')}")

def join(*segments):
    return ("\r".join(segments) + "\r").encode("ascii")

def order(when, control):
    insurance = [segment("IN1", f1=str(i), f2=f"^{plan}",
                         f3=f"{number}^^^&{PAYER_NUMBER_OID}&ISO^{number_type}",
                         f4=payer, f12=COVERED_FROM, f13=COVERED_TO, f17="SEL^Self^HL70063", f36=MEMBER_ID)
                 for i, (payer, plan, _, (number, number_type)) in enumerate(COVERAGE, 1)]
    return join(msh(KIDNEY, DENTAL, when, "OMG^O19^OMG_O19", control), pid(False), *insurance,
                segment("ORC", f1="NW", f2=REFERRAL_EI, f12=provider(VOSS)),
                segment("TQ1", f8=SEEN_BY),
                segment("OBR", f2=REFERRAL_EI, f4=SERVICE, f16=provider(VOSS), f31="^" + v2(REQUEST)))

def status(when, control, code, state, reason="", from_kidney=False, with_provider=False):
    sender, receiver = (KIDNEY, DENTAL) if from_kidney else (DENTAL, KIDNEY)
    return join(msh(sender, receiver, when, "OSU^O51^OSU_O51", control), pid(not from_kidney),
                segment("ORC", f1=code, f2=REFERRAL_EI, f5=state,
                        f12=provider(VOSS) if with_provider else "", f16="^" + v2(reason) if reason else ""))

def appointment(when, control, event, action, start):
    return join(msh(DENTAL, KIDNEY, when, f"SIU^{event}^SIU_S12", control),
                segment("SCH", f2=f"NS-APT-20270204-01^^{APPOINTMENT_OID}^ISO", f6=SERVICE_NO_TEXT,
                        f16="^Referral Coordinator", f20="^SYSTEM", f26=REFERRAL_EI),
                segment("TQ1", f7=utc(start) + "+0000"), pid(True), segment("RGS", f1="1", f2=action),
                segment("AIP", f1="1", f2=action, f3=provider(OKAFOR)))

# ---------------------------------------------------------------- C-CDA

def code(value, system, display, tag="code", inner="", typed=False):
    kind = ' xsi:type="CD"' if typed else ""
    attrs = f'{tag}{kind} code="{value}" codeSystem="{system}" displayName="{escape(display)}"'
    return f"<{attrs}>{inner}</{tag}>" if inner else f"<{attrs}/>"

def template(root, extension=None, legacy=True):
    out = f'<templateId root="{root}"/>' if legacy or not extension else ""
    return out + (f'<templateId root="{root}" extension="{extension}"/>' if extension else "")

def address(o, use="WP"):
    return (f'<addr use="{use}"><streetAddressLine>{o["street"]}</streetAddressLine><city>{o["city"]}</city>'
            f'<state>{o["state"]}</state><postalCode>{o["zip"]}</postalCode><country>US</country></addr>')

phone = lambda o, use="WP": f'<telecom use="{use}" value="tel:+1-{o["phone"]}"/>'
person = lambda p: f"<name><given>{p['given']}</given><family>{p['family']}</family><suffix>{p['suffix']}</suffix></name>"

def organization(o, tag):
    return f'<{tag}><id root="{o["oid"]}"/><id root="{NPI}" extension="{o["npi"]}"/><name>{escape(o["name"])}</name>{phone(o)}{address(o)}</{tag}>'

def author(p, day):
    return (f'<author>{template("2.16.840.1.113883.10.20.22.4.119")}<time value="{day}"/><assignedAuthor>'
            f'<id root="{NPI}" extension="{p["npi"]}"/>{code(p["taxonomy"][0], "2.16.840.1.113883.6.101", p["taxonomy"][1])}'
            f"</assignedAuthor></author>")

def document(name, when, writer, reader, templates, kind, title, body, encounter=None, answers=False):
    """The document header, which every C-CDA here shares, around a body."""
    o, day = writer["org"], when.strftime("%Y%m%d")
    asked = BACKGROUND if o is KIDNEY else "NI"
    ids = f'<id root="{KIDNEY_MRN_OID}" extension="{PATIENT["kidney_mrn"]}"/>'
    if o is DENTAL:
        ids += f'<id root="{DENTAL_MRN_OID}" extension="{PATIENT["dental_mrn"]}"/>'
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<ClinicalDocument xmlns="urn:hl7-org:v3" xmlns:sdtc="urn:hl7-org:sdtc" '
           'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">',
           '<realmCode code="US"/><typeId root="2.16.840.1.113883.1.3" extension="POCD_HD000040"/>',
           template("2.16.840.1.113883.10.20.22.1.1", "2015-08-01"), template(templates, "2015-08-01"),
           f'<id root="{uid(name + "/document")}"/>', code(kind[0], LOINC, kind[1]), f"<title>{escape(title)}</title>",
           f'<effectiveTime value="{cda_time(when)}"/>',
           code("N", "2.16.840.1.113883.5.25", "Normal", "confidentialityCode"), '<languageCode code="en-US"/>',
           f'<recordTarget><patientRole>{ids}{address(PATIENT, "HP")}{phone(PATIENT, "HP")}'
           f'<patient><name use="L"><given>{PATIENT["given"]}</given><family>{PATIENT["family"]}</family></name>'
           f'{code("F", "2.16.840.1.113883.5.1", "Female", "administrativeGenderCode")}<birthTime value="{PATIENT["birth"]}"/>'
           f'<raceCode nullFlavor="{asked}"/><ethnicGroupCode nullFlavor="{asked}"/>'
           '<languageCommunication><languageCode code="en"/><preferenceInd value="true"/></languageCommunication>'
           f'</patient>{organization(o, "providerOrganization")}</patientRole></recordTarget>',
           f'<author><time value="{cda_time(when)}"/><assignedAuthor><id root="{NPI}" extension="{writer["npi"]}"/>'
           f'{code(writer["taxonomy"][0], "2.16.840.1.113883.6.101", writer["taxonomy"][1])}{address(o)}{phone(o)}'
           f'<assignedPerson>{person(writer)}</assignedPerson>{organization(o, "representedOrganization")}</assignedAuthor></author>',
           f'<custodian><assignedCustodian>{organization(o, "representedCustodianOrganization")}</assignedCustodian></custodian>',
           f'<informationRecipient><intendedRecipient><informationRecipient>{person(reader)}</informationRecipient>'
           f'<receivedOrganization><name>{escape(reader["org"]["name"])}</name></receivedOrganization></intendedRecipient></informationRecipient>',
           f'<legalAuthenticator><time value="{cda_time(when)}"/><signatureCode code="S"/><assignedEntity>'
           f'<id root="{NPI}" extension="{writer["npi"]}"/>{address(o)}{phone(o)}<assignedPerson>{person(writer)}</assignedPerson>'
           '</assignedEntity></legalAuthenticator>',
           f'<participant typeCode="CALLBCK"><time value="{day}"/><associatedEntity classCode="ASSIGNED">'
           f'<id root="{NPI}" extension="{writer["npi"]}"/>{address(o)}{phone(o)}<associatedPerson>{person(writer)}</associatedPerson>'
           f'<scopingOrganization><name>{escape(o["name"])}</name></scopingOrganization></associatedEntity></participant>']
    if answers:
        out.append(f'<inFulfillmentOf><order><id root="{REFERRAL_OID}" extension="{REFERRAL_ID}"/>'
                   f'{code("57133-1", LOINC, "Referral note")}</order></inFulfillmentOf>')
    if encounter:
        out.append(f'<componentOf><encompassingEncounter><id root="{uid(name + "/encounter")}"/>'
                   f'<effectiveTime><low value="{cda_time(encounter)}"/></effectiveTime><location><healthCareFacility>'
                   f'<id root="{o["oid"]}"/></healthCareFacility></location></encompassingEncounter></componentOf>')
    out += [body, "</ClinicalDocument>", ""]
    return "\n".join(out).encode("utf-8")

def structured(*sections):
    return ("<component><structuredBody>\n" + "\n".join(f"<component>{s}</component>" for s in sections)
            + "\n</structuredBody></component>")

def section(root, extension, loinc, title, text, entries="", legacy=True):
    return (f"<section>{template(root, extension, legacy)}{code(loinc[0], LOINC, loinc[1])}<title>{title}</title>\n"
            f"<text>{text}</text>{entries}</section>")

paragraph = lambda *lines: "".join(f"<paragraph>{escape(x)}</paragraph>" for x in lines)
items = lambda lines, prefix="": "<list>" + "".join(
    f'<item{f""" ID="{prefix}{i}" """.rstrip() if prefix else ""}>{escape(x)}</item>' for i, x in enumerate(lines, 1)) + "</list>"
medication_line = lambda m: m[0] + (f" ({m[2]})" if m[2] else "")

def reason(name, day):
    """The one entry 360X always requires here: it carries the referral id."""
    act = (f'<entry><act classCode="PCPR" moodCode="INT">{template("2.16.840.1.113883.10.20.22.4.140")}'
           f'<id root="{REFERRAL_OID}" extension="{REFERRAL_ID}"/>'
           f'{code("103696004", SNOMED, "Patient referral to specialist")}<text><reference value="#reason"/></text>'
           f'<statusCode code="active"/><effectiveTime value="{day}"/>'
           f'{author(VOSS, day)}</act></entry>')
    return section("1.3.6.1.4.1.19376.1.5.3.1.3.1", "2014-06-09", ("42349-1", "Reason for referral"), "Reason for Referral",
                   f'<paragraph ID="reason">{escape(REQUEST)}</paragraph>', act)

def history(*lines):
    return section("1.3.6.1.4.1.19376.1.5.3.1.3.4", None, ("10164-2", "History of present illness"),
                   "History of Present Illness", paragraph(*lines))

def assessment(text):
    return section("2.16.840.1.113883.10.20.22.2.9", "2014-06-09", ("51847-2", "Assessment and plan"),
                   "Assessment and Plan", text)

def problem_section(name, writer, day, problems, coded=True):
    """problems: (text, value element, first day known, last day or None)."""
    entries = ""
    if coded:
        for i, (text, value, low, high) in enumerate(problems, 1):
            low_tag = f'<low value="{low}"/>' if low else '<low nullFlavor="UNK"/>'
            time = f"<effectiveTime>{low_tag}{f'<high value={chr(34)}{high}{chr(34)}/>' if high else ''}</effectiveTime>"
            concern = f'<low value="{day}"/>' if not high else f'<low value="{low}"/><high value="{high}"/>'
            entries += (
                f'<entry typeCode="DRIV"><act classCode="ACT" moodCode="EVN">{template("2.16.840.1.113883.10.20.22.4.3", "2015-08-01")}'
                f'<id root="{uid(f"{name}/concern{i}")}"/>{code("CONC", "2.16.840.1.113883.5.6", "Concern")}'
                f'<statusCode code="{"completed" if high else "active"}"/><effectiveTime>{concern}</effectiveTime>{author(writer, day)}'
                f'<entryRelationship typeCode="SUBJ"><observation classCode="OBS" moodCode="EVN">'
                f'{template("2.16.840.1.113883.10.20.22.4.4", "2015-08-01")}<id root="{uid(f"{name}/problem{i}")}"/>'
                f'{code("55607006", SNOMED, "Problem", inner=code("75326-9", LOINC, "Problem", "translation"))}'
                f'<text><reference value="#problem{i}"/></text><statusCode code="completed"/>{time}{value(i)}'
                f"{author(writer, day)}</observation></entryRelationship></act></entry>")
    root = "2.16.840.1.113883.10.20.22.2.5" + (".1" if coded else "")
    return section(root, "2015-08-01", ("11450-4", "Problem list"), "Problems", items([p[0] for p in problems], "problem"), entries)

def medical_problem(name, snomed, icd):
    def value(i):
        text = f'<originalText><reference value="#problem{i}"/></originalText>'
        icd_code = code(icd, ICD10, name, "translation")
        if snomed:
            return code(snomed[0], SNOMED, snomed[1], "value", text + icd_code, typed=True)
        return f'<value xsi:type="CD" nullFlavor="OTH">{text}{icd_code}</value>'
    return value

def dental_problem(i):
    """Dentists do not code diagnoses: the finding is text, and says that it was not coded."""
    return f'<value xsi:type="CD" nullFlavor="OTH"><originalText><reference value="#problem{i}"/></originalText></value>'

def allergy_section(name, writer, day, coded=True):
    entry = ""
    if coded:
        entry = (
            f'<entry typeCode="DRIV"><act classCode="ACT" moodCode="EVN">{template("2.16.840.1.113883.10.20.22.4.30", "2015-08-01")}'
            f'<id root="{uid(name + "/allergy-concern")}"/>{code("CONC", "2.16.840.1.113883.5.6", "Concern")}<statusCode code="active"/>'
            f'<effectiveTime><low value="{day}"/></effectiveTime>{author(writer, day)}<entryRelationship typeCode="SUBJ">'
            f'<observation classCode="OBS" moodCode="EVN" negationInd="true">{template("2.16.840.1.113883.10.20.22.4.7", "2014-06-09")}'
            f'<id root="{uid(name + "/allergy")}"/>{code("ASSERTION", "2.16.840.1.113883.5.4", "Assertion")}'
            f'<text><reference value="#allergy"/></text><statusCode code="completed"/><effectiveTime><low nullFlavor="NA"/></effectiveTime>'
            f'{code("416098002", SNOMED, "Allergy to drug", "value", typed=True)}{author(writer, day)}'
            '<participant typeCode="CSM"><participantRole classCode="MANU"><playingEntity classCode="MMAT"><code nullFlavor="NA"/>'
            "</playingEntity></participantRole></participant></observation></entryRelationship></act></entry>")
    root = "2.16.840.1.113883.10.20.22.2.6" + (".1" if coded else "")
    return section(root, "2015-08-01", ("48765-2", "Allergies and adverse reactions"), "Allergies",
                   f'<paragraph ID="allergy">{ALLERGY}.</paragraph>', entry)

def medication_section(name, writer, day, coded=True):
    entries = ""
    if coded:
        for i, (drug, rx, _) in enumerate(MEDICATIONS, 1):
            entries += (
                f'<entry typeCode="DRIV"><substanceAdministration classCode="SBADM" moodCode="EVN">'
                f'{template("2.16.840.1.113883.10.20.22.4.16", "2014-06-09")}<id root="{uid(f"{name}/medication{i}")}"/>'
                f'<text><reference value="#medication{i}"/></text><statusCode code="active"/>'
                '<effectiveTime xsi:type="IVL_TS"><low nullFlavor="UNK"/></effectiveTime><doseQuantity nullFlavor="UNK"/>'
                f'<consumable><manufacturedProduct classCode="MANU">{template("2.16.840.1.113883.10.20.22.4.23", "2014-06-09")}'
                f'<manufacturedMaterial>{code(rx[0], RXNORM, rx[1], inner=f"<originalText><reference value={chr(34)}#medication{i}{chr(34)}/></originalText>")}'
                f"</manufacturedMaterial></manufacturedProduct></consumable>{author(writer, day)}</substanceAdministration></entry>")
    root = "2.16.840.1.113883.10.20.22.2.1" + (".1" if coded else "")
    return section(root, "2014-06-09", ("10160-0", "History of medication use"), "Medications",
                   items([medication_line(m) for m in MEDICATIONS], "medication"), entries)

def payers():
    dashed = lambda d: f"{d[:4]}-{d[4:6]}-{d[6:]}"
    rows = [f"{use}: {plan}. Payer: {payer}. Member ID: {MEMBER_ID}. Valid {dashed(COVERED_FROM)} to {dashed(COVERED_TO)}."
            for payer, plan, use, _ in COVERAGE]
    return section("2.16.840.1.113883.10.20.22.2.18", "2015-08-01", ("48768-6", "Payers"), "Insurance", items(rows))

VISIT = at("2027-02-02 09:00")

def request_coded(name, when):
    day = when.strftime("%Y%m%d")
    problems = [(n, medical_problem(n, s, icd), onset, None) for n, s, icd, onset in PROBLEMS]
    return document(name, when, VOSS, OKAFOR, "2.16.840.1.113883.10.20.22.1.14", ("57133-1", "Referral note"),
                    "Referral Note: oral evaluation before kidney transplant",
                    structured(reason(name, day), history(HISTORY), problem_section(name, VOSS, day, problems),
                               medication_section(name, VOSS, day), allergy_section(name, VOSS, day),
                               assessment(items(PRECAUTIONS)), payers()), VISIT)

def request_text(name, when):
    """The same facts with text in the sections. C-CDA's Referral Note demands coded problems, medications
    and allergies, so a text note cannot be one. 360X also accepts a Progress Note, which has no such rule."""
    day = when.strftime("%Y%m%d")
    return document(name, when, VOSS, OKAFOR, "2.16.840.1.113883.10.20.22.1.9", ("11506-3", "Progress note"),
                    "Nephrology visit note with referral to dentist",
                    structured(reason(name, day), history(HISTORY),
                               problem_section(name, VOSS, day, [(p[0],) for p in PROBLEMS], False),
                               medication_section(name, VOSS, day, False), allergy_section(name, VOSS, day, False),
                               assessment(items(PRECAUTIONS)), payers()), VISIT)

def letter(when):
    lines = [KIDNEY["name"], f"{KIDNEY['street']}, {KIDNEY['city']}, {KIDNEY['state']} {KIDNEY['zip']}",
             f"Phone {KIDNEY['phone']}", "", when.strftime("%Y-%m-%d"), f"Referral {REFERRAL_ID}", f"Please see by {SEEN_BY[:4]}-{SEEN_BY[4:6]}-{SEEN_BY[6:]}", "",
             f"To: Samuel Okafor, DDS, {DENTAL['name']}",
             f"Re: {PATIENT['given']} {PATIENT['family']}, born 1968-09-12, our chart {PATIENT['kidney_mrn']}", "",
             "Dear Dr. Okafor,", "", "REASON FOR REFERRAL", REQUEST, "", "HISTORY", HISTORY, "",
             "PROBLEMS", *["- " + p[0] for p in PROBLEMS], "",
             "MEDICATIONS", *["- " + medication_line(m) for m in MEDICATIONS], "",
             "ALLERGIES", ALLERGY + ".", "", "PLEASE NOTE", *["- " + p for p in PRECAUTIONS], "",
             "INSURANCE", *[f"- {use}: {plan}, payer {payer}, member ID {MEMBER_ID}" for payer, plan, use, _ in COVERAGE], "",
             "Sincerely,", "Helen Voss, MD", "Nephrology"]
    out = []
    for line in lines:                       # wrap at 90 characters, as a printed letter would
        while len(line) > 90:
            cut = line.rfind(" ", 0, 90)
            out.append(line[:cut]); line = line[cut + 1:]
        out.append(line)
    return "\n".join(out) + "\n"

def pdf(text):
    """A one-page PDF with real text in it, written by hand so that no library is needed."""
    show = "".join(f"({l.translate(str.maketrans({'(': chr(92)+'(', ')': chr(92)+')', chr(92): chr(92)*2}))}) Tj T*\n" for l in text.splitlines())
    stream = f"BT /F1 9 Tf 11.5 TL 54 750 Td\n{show}ET".encode("ascii")
    objects = [b"<< /Type /Catalog /Pages 2 0 R >>", b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
               b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>",
               b"<< /Length %d >>\nstream\n%s\nendstream" % (len(stream), stream),
               b"<< /Type /Font /Subtype /Type1 /BaseFont /Courier >>"]
    out, offsets = b"%PDF-1.4\n", []
    for i, o in enumerate(objects, 1):
        offsets.append(len(out)); out += b"%d 0 obj\n%s\nendobj\n" % (i, o)
    table = b"".join(b"%010d 00000 n \n" % o for o in offsets)
    return out + (b"xref\n0 6\n0000000000 65535 f \n%strailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (table, len(out)))

def request_unstructured(name, when, media, content):
    data = base64.b64encode(content).decode()
    body = f'<component><nonXMLBody><text mediaType="{media}" representation="B64">{data}</text></nonXMLBody></component>'
    return document(name, when, VOSS, OKAFOR, "2.16.840.1.113883.10.20.22.1.10", ("57133-1", "Referral note"),
                    "Referral letter: oral evaluation before kidney transplant", body)

def consultation(name, when, encounter, title, final):
    day = when.strftime("%Y%m%d")
    ends = [None, "20270211", "20270211"] if final else [None] * 3
    problems = [(f, dental_problem, "20270204", end) for f, end in zip(FINDINGS, ends)]
    parts = [reason_text()]
    if final:
        done = [f"{d[:4]}-{d[4:6]}-{d[6:]}: {t}" for d, t in TREATMENT]
        parts += [history("Ms. Brooks was examined on 4 February 2027 at your request. The findings then are listed under Problems. "
                          "All planned treatment has been done."),
                  problem_section(name, OKAFOR, day, problems), allergy_section(name, OKAFOR, day),
                  section("2.16.840.1.113883.10.20.22.2.7", "2014-06-09", ("47519-4", "History of procedures"), "Treatment", items(done)),
                  assessment(items(OUTCOME))]
    else:
        parts += [history("Ms. Brooks was examined on 4 February 2027 at your request. She has had no dental care in more than three years."),
                  section("2.16.840.1.113883.10.20.2.10", "2015-08-01", ("29545-1", "Physical findings"), "Oral Examination", paragraph(EXAM)),
                  problem_section(name, OKAFOR, day, problems), allergy_section(name, OKAFOR, day),
                  assessment(items(PLAN) + "<paragraph>Questions for Dr. Voss</paragraph>" + items(QUESTIONS))]
    return document(name, when, OKAFOR, VOSS, "2.16.840.1.113883.10.20.22.1.4", ("11488-4", "Consultation note"), title,
                    structured(*parts), encounter, answers=True)

def reason_text():
    return section("1.3.6.1.4.1.19376.1.5.3.1.3.1", "2014-06-09", ("42349-1", "Reason for referral"), "Reason for Referral",
                   paragraph("Oral evaluation before kidney transplant, requested by Dr. Helen Voss."))

# ---------------------------------------------------------------- XDM package

V2_KINDS = {"OMG": ("General clinical order", "O19", "OMG_O19"), "OSU": ("Order status update", "O51", "OSU_O51"),
            "SIU": ("Schedule information", "S12", "SIU_S12")}
DOCUMENT_ENTRY = "urn:uuid:7edca82f-054d-47f2-a032-9b2a5b5186c1"

def slot(name, *values):
    return f'<rim:Slot name="{name}"><rim:ValueList>' + "".join(f"<rim:Value>{escape(v)}</rim:Value>" for v in values) + "</rim:ValueList></rim:Slot>"

label = lambda text: f'<rim:Name><rim:LocalizedString value="{escape(text)}"/></rim:Name>'

def classification(key, scheme, target, value="", display="", system="", slots=""):
    inner = slots or slot("codingScheme", system) + label(display)
    return (f'<rim:Classification id="urn:uuid:{uid(key)}" classificationScheme="urn:uuid:{scheme}" classifiedObject="{target}" '
            f'nodeRepresentation="{value}">{inner}</rim:Classification>')

def external(key, scheme, target, value, display):
    return (f'<rim:ExternalIdentifier id="urn:uuid:{uid(key)}" identificationScheme="urn:uuid:{scheme}" registryObject="{target}" '
            f'value="{escape(value)}">{label(display)}</rim:ExternalIdentifier>')

def package(name, when, sender, files):
    """files: list of (file name in the package, content, kind) where kind is an HL7 v2 type or a C-CDA code."""
    receiver = DENTAL if sender is KIDNEY else KIDNEY
    kidney_id = f"{PATIENT['kidney_mrn']}^^^&{KIDNEY_MRN_OID}&ISO"
    dental_id = f"{PATIENT['dental_mrn']}^^^&{DENTAL_MRN_OID}&ISO"
    referral = slot("urn:ihe:iti:xds:2013:referenceIdList", f"{REFERRAL_ID}^^^&{REFERRAL_OID}&ISO^urn:ihe:iti:xds:2013:referral")
    writer = VOSS if sender is KIDNEY else OKAFOR
    author_slots = (slot("authorPerson", f"{writer['npi']}^{writer['family']}^{writer['given']}^^^Dr.^^^&{NPI}&ISO")
                    + slot("authorInstitution", f"{sender['name']}^^^^^^^^^{sender['oid']}")
                    + slot("authorTelecommunication", f"^^Internet^{sender['direct']}"))
    # The patient is always known by the referring practice's number (360X, X.1.3.1 and X.1.3.2).
    source_id = kidney_id if sender is KIDNEY else dental_id
    known_id = None if sender is KIDNEY else kidney_id
    entries, links = [], []
    subset = f"urn:uuid:{uid(name + '/submission-set')}"
    for i, (filename, content, kind) in enumerate(files, 1):
        key, target = f"{name}/entry{i}", f"urn:uuid:{uid(f'{name}/entry{i}')}"
        if kind in V2_KINDS:
            text, event, structure = V2_KINDS[kind]
            mime = "x-application/hl7-v2+er7"
            class_code = (kind, text, "2.16.840.1.113883.18.30")
            type_code = (structure, text + " message structure", "2.16.840.1.113883.18.214")
            format_code = (f"urn:ihe:pcc:360x:hl7:{kind}:{event}:2017", text, "1.3.6.1.4.1.19376.1.2.3")
            title = text
        else:
            loinc, title, unstructured = kind
            mime = "text/xml"
            class_code = type_code = (loinc, title, LOINC)
            format_code = ("urn:hl7-org:sdwg:ccda-nonXMLBody:2.1" if unstructured else "urn:hl7-org:sdwg:ccda-structuredBody:2.1",
                           "C-CDA R2.1", "1.3.6.1.4.1.19376.1.2.3")
        entries.append(
            f'<rim:ExtrinsicObject id="{target}" objectType="{DOCUMENT_ENTRY}" mimeType="{mime}" status="urn:oasis:names:tc:ebxml-regrep:StatusType:Approved">'
            + slot("creationTime", utc(when)) + slot("hash", hashlib.sha1(content).hexdigest()) + slot("languageCode", "en-US")
            + slot("size", str(len(content))) + slot("sourcePatientId", source_id)
            + slot("sourcePatientInfo", f"PID-3|{source_id}", f"PID-5|{PATIENT['family']}^{PATIENT['given']}^^^", f"PID-7|{PATIENT['birth']}",
                   f"PID-8|{PATIENT['sex']}", f"PID-11|{PATIENT['street']}^^{PATIENT['city']}^{PATIENT['state']}^{PATIENT['zip']}^USA")
            + slot("URI", filename) + referral + label(title)
            + classification(key + "/author", "93606bcf-9494-43ec-9b4e-a7748d1a838d", target, slots=author_slots)
            + classification(key + "/class", "41a5887f-8865-4c09-adf7-e362475b143a", target, *class_code)
            + classification(key + "/confidentiality", "f4f85eac-e6cb-4883-b524-f2705394840f", target, "N", "Normal", "2.16.840.1.113883.5.25")
            + classification(key + "/format", "a09d5840-386c-46f2-b5ad-9c3699a4309d", target, *format_code)
            + classification(key + "/facility", "f33fb8ac-18af-42cc-ae0e-ed0b0bdb91e1", target, "35971002", "Ambulatory care site", SNOMED)
            + classification(key + "/setting", "cccf5598-8b07-4b77-a05e-ae952c785ead", target, *sender["practice"], SNOMED)
            + classification(key + "/type", "f0306f51-975f-434e-a61c-c59651d33983", target, *type_code)
            + (external(key + "/patient", "58a6f841-87b3-4a3e-92fd-a8ffeff98427", target, known_id, "XDSDocumentEntry.patientId") if known_id else "")
            + external(key + "/unique", "2e82c1f6-a085-4c72-9da3-8640a32e42ab", target, oid(key + "/unique"), "XDSDocumentEntry.uniqueId")
            + "</rim:ExtrinsicObject>")
        links.append(f'<rim:Association id="urn:uuid:{uid(key + "/link")}" associationType="urn:oasis:names:tc:ebxml-regrep:AssociationType:HasMember" '
                     f'sourceObject="{subset}" targetObject="{target}">{slot("SubmissionSetStatus", "Original")}</rim:Association>')
    submission = (
        f'<rim:RegistryPackage id="{subset}" status="urn:oasis:names:tc:ebxml-regrep:StatusType:Approved">'
        + slot("submissionTime", utc(when))
        + slot("intendedRecipient", f"{receiver['name']}^^^^^^^^^{receiver['oid']}||^^Internet^{receiver['direct']}")
        + referral + label(f"Referral {REFERRAL_ID} XDM/1.0/DDM+360x")
        + classification(name + "/set-author", "a7058bb9-b4e4-4307-ba5b-e3f0ab85e12d", subset, slots=author_slots)
        + classification(name + "/set-content", "aa543740-bdda-424e-8c96-df4873be8500", subset, "57133-1", "Referral note", LOINC)
        + (external(name + "/set-patient", "6b5aea1a-874d-4603-a4bc-96a0a7b38446", subset, known_id, "XDSSubmissionSet.patientId") if known_id else "")
        + external(name + "/set-source", "554ac39e-e3fe-47fe-b233-965d2a147832", subset, sender["oid"], "XDSSubmissionSet.sourceId")
        + external(name + "/set-unique", "96fdda7c-d067-4183-912e-bf5ee74998a8", subset, oid(name + "/submission"), "XDSSubmissionSet.uniqueId")
        + "</rim:RegistryPackage>"
        + f'<rim:Classification id="urn:uuid:{uid(name + "/set-node")}" classifiedObject="{subset}" classificationNode="urn:uuid:a54d6aa5-d40d-43f9-88c5-b4633d873bdd"/>')
    metadata = ('<?xml version="1.0" encoding="UTF-8"?>\n<lcm:SubmitObjectsRequest xmlns:lcm="urn:oasis:names:tc:ebxml-regrep:xsd:lcm:3.0" '
                'xmlns:rim="urn:oasis:names:tc:ebxml-regrep:xsd:rim:3.0"><rim:RegistryObjectList>\n'
                + "\n".join(entries + [submission] + links) + "\n</rim:RegistryObjectList></lcm:SubmitObjectsRequest>\n").encode("utf-8")
    links_html = "".join(f'<li><a href="IHE_XDM/SUBSET01/{f}">{f}</a></li>' for f, _, _ in files)
    index = ('<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE html PUBLIC "-//W3C//DTD XHTML Basic 1.1//EN" "http://www.w3.org/TR/xhtml-basic/xhtml-basic11.dtd">\n'
             f'<html xmlns="http://www.w3.org/1999/xhtml"><head><title>Referral {REFERRAL_ID}</title></head><body><h1>Referral {REFERRAL_ID}</h1>'
             f'<p>From {escape(sender["name"])}. Synthetic test data.</p><p>Patient {PATIENT["given"]} {PATIENT["family"]}, {source_id.split("^")[0]}</p>'
             f'<ul>{links_html}</ul><p><a href="README.TXT">README.TXT</a></p></body></html>\n').encode()
    readme = (f"Created for: {sender['name']}, {sender['phone']}\r\nCreated by: OHIA test data 360x/tools/build.py\r\n"
              "Vendor: Oral Health Interoperability Alliance\r\nSynthetic test data. No real patient.\r\n\r\n"
              "IHE_XDM/SUBSET01/METADATA.XML describes the files beside it.\r\nINDEX.HTM lists them.\r\n").encode("ascii")
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_STORED) as z:
        for path, content in [("README.TXT", readme), ("INDEX.HTM", index), ("IHE_XDM/SUBSET01/METADATA.XML", metadata)] + [
                ("IHE_XDM/SUBSET01/" + f, c) for f, c, _ in files]:
            info = zipfile.ZipInfo(path, (2027, 1, 1, 0, 0, 0)); info.external_attr = 0o644 << 16
            z.writestr(info, content)
    return out.getvalue()

# ---------------------------------------------------------------- the set

def build(target):
    summary = []
    def write(folder, title, when, message, document=None, kind=None, extra=None, packaged=True, sender=KIDNEY):
        place = target / folder; place.mkdir(parents=True, exist_ok=True)
        files = [("DOC00001.HL7", message, message.split(b"\r")[0].split(b"|")[8].split(b"^")[0].decode())]
        (place / "message.hl7").write_bytes(message)
        if document:
            (place / "document.xml").write_bytes(document); files.append(("DOC00002.XML", document, kind))
        for filename, content in (extra or {}).items():
            (place / filename).write_bytes(content)
        if packaged:
            (place / "package.zip").write_bytes(package(folder, when, sender, files))
        summary.append((folder, title, when, message))

    sent = at("2027-02-02 11:00")
    note, text = letter(sent).encode("ascii"), ("57133-1", "Referral note", True)
    write("01-request-coded", "Referral request, coded", sent, order(sent, "KHC-1001"),
          request_coded("01-request-coded", sent), ("57133-1", "Referral note", False))
    write("02-request-semi-structured", "The same request: text in the sections", sent, order(sent, "KHC-1002"),
          request_text("02-request-semi-structured", sent), ("11506-3", "Progress note", False))
    write("03a-request-text-in-ccda", "The same request: one block of text in a C-CDA. Not standard 360X", sent, order(sent, "KHC-1003"),
          request_unstructured("03a-request-text-in-ccda", sent, "text/plain", note), text)
    write("03b-request-pdf-in-ccda", "The same request: a PDF in a C-CDA. Not standard 360X", sent, order(sent, "KHC-1004"),
          request_unstructured("03b-request-pdf-in-ccda", sent, "application/pdf", pdf(note.decode())), text, {"letter.pdf": pdf(note.decode())})
    write("03c-request-plain-letter", "The same request: a plain letter beside the order. Not standard 360X", sent, order(sent, "KHC-1005"),
          extra={"letter.txt": note}, packaged=False)
    reply, visit = at("2027-02-02 11:30"), at("2027-02-04 10:00")
    reply_with = lambda folder, title, when, message, **k: write(folder, title, when, message, sender=DENTAL, **k)
    reply_with("04-accept", "The dentist accepts", reply, status(reply, "NS-2001", "OK", "IP"))
    reply_with("05-appointment-booked", "Appointment booked for 2027-02-04 10:00", reply, appointment(reply, "NS-2002", "S12", "A", visit))
    interim, final = at("2027-02-04 11:15"), at("2027-03-16 11:30")
    reply_with("06-interim-result", "Interim result: findings, plan and questions", interim, status(interim, "NS-2003", "SC", "A"),
               document=consultation("06-interim-result", interim, visit, "Dental consultation: findings and plan", False),
               kind=("11488-4", "Consultation note", False))
    reply_with("07-outcome", "Outcome: treatment complete, no active oral infection", final, status(final, "NS-2004", "SC", "CM"),
               document=consultation("07-outcome", final, at("2027-03-16 10:00"), "Dental consultation: final report", True),
               kind=("11488-4", "Consultation note", False))
    later = at("2027-02-03 09:00")
    reply_with("08a-decline", "Variant: declined at once", reply, status(reply, "NS-2101", "UA", "CA", "Unable to schedule the patient within the time requested"))
    reply_with("08b-decline-after-accept", "Variant: declined after accepting", at("2027-02-09 09:00"),
               status(at("2027-02-09 09:00"), "NS-2102", "UA", "CA", "Cannot contact patient"))
    reply_with("08c-appointment-rescheduled", "Variant: appointment moved to 2027-02-09 10:00", later,
               appointment(later, "NS-2103", "S13", "U", at("2027-02-09 10:00")))
    reply_with("08d-appointment-cancelled", "Variant: appointment cancelled", later, appointment(later, "NS-2104", "S15", "D", visit))
    reply_with("08e-no-show", "Variant: patient did not come", at("2027-02-04 12:00"), appointment(at("2027-02-04 12:00"), "NS-2105", "S26", "D", visit))
    write("08f-cancel-request", "Variant: the kidney practice asks to cancel", later,
          status(later, "KHC-1101", "CA", "CA", "Patient chose another dentist", from_kidney=True, with_provider=True))
    reply_with("08g-cancel-confirmed", "Variant: the dentist confirms the cancellation", at("2027-02-03 10:00"),
               status(at("2027-02-03 10:00"), "NS-2106", "CR", "CA"))

    page = ["# The messages, in readable form", "", "Written by `tools/build.py`. Do not edit. HL7 v2 separates segments with a carriage return; "
            "here each is on its own line.", ""]
    for folder, title, when, message in summary:
        page += [f"## {title}", "", f"[`{folder}/`]({folder}/), sent {when:%Y-%m-%d %H:%M} (Cincinnati time)", "", "```", *message.decode().strip("\r").split("\r"), "```", ""]
    (target / "MESSAGES.md").write_text("\n".join(page), encoding="utf-8")

if __name__ == "__main__":
    build(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "uc08-kidney")
