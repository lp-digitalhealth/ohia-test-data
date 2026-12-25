"""Prior authorization requests that name the Da Vinci PAS profile carry what it requires."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAS = "http://hl7.org/fhir/us/davinci-pas/StructureDefinition/"
CDT = "http://www.ada.org/cdt"


def requests():
    for path in sorted((ROOT / "fhir-resources").rglob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        for r in [data, *(e.get("resource", {}) for e in data.get("entry", []))] if isinstance(data, dict) else []:
            if r.get("resourceType") == "Claim" and PAS + "profile-claim" in r.get("meta", {}).get("profile", []):
                yield path.relative_to(ROOT), r


def urls(element):
    return {e["url"].removeprefix(PAS) for e in element.get("extension", [])}


class PriorAuthorizationRequests(unittest.TestCase):
    def test_required_parts(self):
        found = list(requests())
        self.assertEqual(len({r["id"] for _, r in found}), 5)
        for path, r in found:
            with self.subTest(file=str(path)):
                for member in r["careTeam"]:
                    self.assertIn("extension-careTeamClaimScope", urls(member))
                for item in r["item"]:
                    self.assertLessEqual({"extension-serviceItemRequestType", "extension-certificationType"}, urls(item))
                    self.assertTrue(item["category"]["coding"][0]["code"])
                    self.assertTrue(item["locationCodeableConcept"]["coding"][0]["code"])

    def test_only_the_dental_code_is_listed(self):
        """The PAS errors on the list are about CDT codes and nothing else."""
        groups = json.loads((ROOT / "validation" / "accepted.json").read_text(encoding="utf-8"))["groups"]
        listed = [e for g in groups for e in g["errors"] if "davinci-pas" in e["about"]]
        self.assertTrue(listed)
        dental = {(r["id"], i) for _, r in requests() for i, item in enumerate(r["item"])
                  if item["productOrService"]["coding"][0]["system"] == CDT}
        for e in listed:
            with self.subTest(file=e["file"], place=e["place"]):
                self.assertRegex(e["place"], r"\.item\[\d+\]\.productOrService$")
                index = int(e["place"].split("item[")[1].split("]")[0])
                name = e["place"].split(".")[0].split("/")[-1]
                name = Path(e["file"]).stem if name == "Claim" else name
                self.assertIn((name, index), dental)


if __name__ == "__main__":
    unittest.main()
