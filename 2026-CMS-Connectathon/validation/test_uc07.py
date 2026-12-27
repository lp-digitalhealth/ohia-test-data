"""UC07: the radiographs can be retrieved as DICOM, Linda's subscription follows the referral, and old faults stay out."""
import base64
import json
import re
import struct
import unittest
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "fhir-resources"
UC07 = DATA / "purpose-built/uc07-pediatric-rootcanal"
CHART = DATA / "purpose-built/g10-patient-api/joe-castle"
STUDIES = {"interaction-01/imagingstudy-periapical.json": "interaction-01/dicom/radiograph-periapical.dcm",
           "interaction-01/imagingstudy-bitewing.json": "interaction-01/dicom/radiograph-bitewing.dcm",
           "interaction-04/imagingstudy-postop.json": "interaction-04/dicom/radiograph-postop.dcm"}
LONG = {b"OB", b"OW", b"SQ", b"UN", b"UT"}


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def dicom(path):
    """{tag: value} of a file in Explicit VR Little Endian without sequences, which is how build_dicom.py writes them."""
    data, at, found = path.read_bytes(), 132, {}
    assert data[128:132] == b"DICM", path
    while at < len(data):
        group, element, vr = struct.unpack_from("<HH2s", data, at)
        size, head = (struct.unpack_from("<I", data, at + 8)[0], 12) if vr in LONG else (struct.unpack_from("<H", data, at + 6)[0], 8)
        value = data[at + head:at + head + size]
        if vr == b"US":
            value = struct.unpack("<H", value)[0]
        elif vr not in LONG | {b"UL"}:
            value = value.decode().rstrip(" \0")
        found[f"{group:04X}{element:04X}"] = value
        at += head + size
    return found


def texts(node):
    """Every text in a resource, also what is inside an attachment."""
    if isinstance(node, dict):
        for key, value in node.items():
            if key == "data" and isinstance(value, str) and str(node.get("contentType", "")).startswith("text/"):
                yield base64.b64decode(value).decode()
            else:
                yield from texts(value)
    elif isinstance(node, list):
        for value in node:
            yield from texts(value)
    elif isinstance(node, str):
        yield node


class Uc07(unittest.TestCase):
    def test_each_study_can_be_retrieved_by_smart_imaging_access(self):
        patient = load(UC07 / "base/patients/patient-joe-castle.json")
        numbers = {i["value"] for i in patient["identifier"]}
        for study_file, image_file in STUDIES.items():
            with self.subTest(study_file):
                study = load(UC07 / "interactions" / study_file)
                self.assertEqual(["IO"], [m["code"] for m in study["modality"]])
                endpoint = load(DATA / "durable/endpoints" / (study["endpoint"][0]["reference"].split("/")[1] + ".json"))
                self.assertEqual("dicom-wado-rs", endpoint["connectionType"]["code"])
                series, = study["series"]
                instance, = series["instance"]
                image = dicom(UC07 / "interactions" / image_file)
                uid = next(i["value"] for i in study["identifier"] if i["system"] == "urn:dicom:uid")
                self.assertEqual(uid, "urn:oid:" + image["0020000D"])
                self.assertEqual(series["uid"], image["0020000E"])
                self.assertEqual([instance["uid"]] * 2, [image["00080018"], image["00020003"]])
                self.assertEqual([instance["sopClass"]["code"]] * 2, ["urn:oid:" + image[t] for t in ("00080016", "00020002")])
                self.assertEqual(series["modality"]["code"], image["00080060"])
                self.assertEqual(study["started"][:10].replace("-", ""), image["00080020"])
                self.assertEqual("Castle^Joe", image["00100010"])
                self.assertIn(image["00100020"], numbers)
                self.assertEqual(patient["birthDate"].replace("-", ""), image["00100030"])
                pixels = image["00280010"] * image["00280011"]
                self.assertEqual(pixels + pixels % 2, len(image["7FE00010"]))
                self.assertGreater(len(set(image["7FE00010"])), 50, "a blank image")
                self.assertEqual(patient["gender"][0].upper(), image["00100040"])
                self.assertEqual("" if "bitewing" in study_file else "R", image["00200060"])
                self.assertIn("not a patient in this scenario", image["00204000"])

    def test_bundles_hold_the_files_and_what_they_point_to(self):
        files = {}
        for folder in (DATA / "durable", UC07):
            for path in folder.rglob("*.json"):
                content = load(path)
                if content.get("resourceType") not in (None, "Bundle"):
                    files.setdefault(f"{content['resourceType']}/{content['id']}", []).append((path.parent.name, content))
        for path in sorted((UC07 / "interactions").rglob("*bundle.json")):
            entries = load(path)["entry"]
            ids = [e["request"]["url"] for e in entries]
            number = int(path.name[12:14]) if path.name.startswith("interaction-0") else 2
            self.assertEqual({"PUT"}, {e["request"]["method"] for e in entries})
            self.assertFalse([i for i in ids if i.startswith("Subscription/")], "it belongs on the server that tells Linda's app")
            self.assertEqual(len(ids), len(set(ids)), path.name)
            for e in entries:
                name = e["request"]["url"]
                resource = e["resource"]
                if (number, name) == (5, "ServiceRequest/servicerequest-referral"):   # Dr. Parker has closed it
                    self.assertEqual("completed", resource["status"])
                    resource = resource | {"status": "active", "note": resource["note"][:-1]}   # the last note says so
                versions = files[name]
                if len(versions) > 1:   # a file for each interaction that changes it: the latest one so far
                    folder = "provider-access" if path.parent.name == "provider-access" else max(
                        f for f, _ in versions if f.startswith("interaction-0") and int(f[-2:]) <= number)
                    versions = [v for v in versions if v[0] == folder]
                self.assertEqual([resource], [content for _, content in versions], f"{path.name}: {name} differs from its file")
                for reference in re.findall(r'"reference": "([A-Z]\w+/[^"]+)"', json.dumps(e["resource"])):
                    self.assertIn(reference, ids, f"{path.name}: {name}")

    def test_linda_follows_joes_referral(self):
        subscription = load(UC07 / "base/subscriptions/subscription-linda-uc07-milestones.json")
        self.assertEqual("Task?patient=Patient/patient-joe-castle", subscription["_criteria"]["extension"][0]["valueString"])
        self.assertEqual("active", subscription["status"])
        self.assertEqual("http://hl7.org/fhir/us/ode/SubscriptionTopic/ode-referral-status", subscription["criteria"])
        phone = load(UC07 / "base/related-persons/relatedperson-linda-castle.json")["telecom"][0]["value"]
        self.assertEqual(phone, subscription["contact"][0]["value"])
        steps = [load(UC07 / f"interactions/interaction-0{n}/task-referral.json")["businessStatus"]["coding"][0]["code"] for n in (1, 2, 4)]
        self.assertEqual(["referral-sent", "appointment-booked", "outcome-final"], steps)

    def test_the_payers_member_number_names_the_code_systems_version(self):
        """CARIN Blue Button 2.2.0 fixes system, version and code of the type of the member number."""
        found = 0
        for path in sorted((UC07 / "interactions").rglob("*.json")):
            content = load(path)
            for r in [e["resource"] for e in content["entry"]] if content.get("resourceType") == "Bundle" else [content]:
                if r.get("id") == "patient-joe-castle-payer":
                    found += 1
                    self.assertIn({"system": "http://terminology.hl7.org/CodeSystem/v2-0203", "version": "5.0.0", "code": "MB"},
                                  r["identifier"][0]["type"]["coding"], path.name)
        self.assertEqual(4, found)

    def test_joe_is_not_sensitive_to_cold(self):
        for folder in (UC07, CHART):
            for path in sorted(folder.rglob("*.json")):
                for text in texts(load(path)):
                    self.assertNotRegex(text, r"(?i)\bcold\b", path.name)
            for path in sorted(folder.rglob("*.txt")):
                self.assertNotRegex(path.read_text(encoding="utf-8"), r"(?i)\bcold\b", path.name)


if __name__ == "__main__":
    unittest.main()
