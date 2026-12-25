"""Provider records claim a profile and hold what US Core requires of them."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "fhir-resources"
TYPES = ("Practitioner", "PractitionerRole", "Organization", "Location")
NUCC = "http://nucc.org/provider-taxonomy"
NOT_CLAIMED = {"pract-dietitian"}  # UC03: no name and no NPI, which US Core requires
ABSENT = "http://hl7.org/fhir/StructureDefinition/data-absent-reason"


def records(node, path):
    if isinstance(node, dict):
        if node.get("resourceType") in TYPES and "id" in node:
            yield path, node
        for value in node.values():
            yield from records(value, path)
    elif isinstance(node, list):
        for value in node:
            yield from records(value, path)


ALL = [r for p in sorted(ROOT.rglob("*.json"))
       for r in records(json.loads(p.read_text(encoding="utf-8")), p.relative_to(ROOT).as_posix())]


def given(node, key):
    """The value is there, or the record says why it is not."""
    return bool(node.get(key)) or any(e.get("url") == ABSENT for e in node.get("_" + key, {}).get("extension", []))


def nucc(role, key):
    return {c["code"] for s in role.get(key, []) for c in s.get("coding", []) if c.get("system") == NUCC}


class ProviderRecords(unittest.TestCase):
    def failing(self, kind, ok):
        found = [r for r in ALL if r[1]["resourceType"] == kind]
        self.assertTrue(found)
        self.assertEqual([], sorted({f"{p}: {r['id']}" for p, r in found if not ok(r)}))

    def test_every_record_claims_a_profile(self):
        self.assertEqual([], sorted({f"{p}: {r['id']}" for p, r in ALL
                                     if r["id"] not in NOT_CLAIMED and not r.get("meta", {}).get("profile")}))

    def test_practitioners_have_an_identifier_and_a_family_name(self):
        self.failing("Practitioner", lambda r: r["id"] in NOT_CLAIMED or r.get("name") and all(given(n, "family") for n in r["name"])
                     and r.get("identifier") and all(given(i, "system") and given(i, "value") for i in r["identifier"]))

    def test_roles_have_contact_details_and_repeat_their_nucc_code_as_specialty(self):
        self.failing("PractitionerRole", lambda r: (r.get("telecom") or r.get("endpoint")) and nucc(r, "code") == nucc(r, "specialty")
                     and r.get("code") and r.get("specialty"))

    def test_a_us_core_claim_is_the_one_for_its_type(self):
        self.assertEqual([], sorted({f"{p}: {r['id']}" for p, r in ALL for c in r.get("meta", {}).get("profile", [])
                                     if "/us/core/" in c and not c.split("|")[0].endswith("/us-core-" + r["resourceType"].lower())}))

    def test_locations_are_named(self):
        self.failing("Location", lambda r: r.get("name"))

    def test_bundles_hold_the_same_record_as_its_own_file(self):
        # The note for people (text) and the time of a response may differ.
        def plain(r):
            meta = {k: v for k, v in r.get("meta", {}).items() if k != "lastUpdated"}
            return {**{k: v for k, v in r.items() if k != "text"}, "meta": meta}
        own = {(r["resourceType"], r["id"]): plain(r) for p, r in ALL if Path(p).stem == r["id"]}
        self.assertEqual([], sorted({f"{p}: {r['id']}" for p, r in ALL
                                     if plain(r) != own.get((r["resourceType"], r["id"]), plain(r))}))

    def test_organizations_are_active_and_named(self):
        self.failing("Organization", lambda r: "active" in r and r.get("name"))


if __name__ == "__main__":
    unittest.main()
