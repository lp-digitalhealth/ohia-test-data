#!/usr/bin/env python3
"""Checks the UC07 Interaction 2 Provider Access fixtures (what DentaQuest returns to Dr. Garcia's practice).

    python3 check_provider_access.py [--c4bb hl7.fhir.us.carin-bb-2.2.0.tgz] [--pdex hl7.fhir.us.davinci-pdex-2.2.0.tgz]

Offline checks (always): every JSON file parses; ids and references; the bundle is a transaction of PUTs that match the files;
the seven resources shared with Interaction 6 are the same logical resources at an earlier time; NO AMOUNT appears anywhere (the
Provider Access API excludes remittances and cost-sharing); the dates run in order and all precede the request; the history
supports the stated findings (nothing on tooth #4, none of the requested codes); the attribution Group ties the member to the
receiving practice from the day of the referral notice; every crosswalk key is present on both sides; the durable endpoint exists.

Profile-structure checks (with the packages): required elements and required slices read from the published packages
(https://packages.fhir.org). THIS IS NOT THE FHIR VALIDATOR: it does not check invariants, FHIRPath, external terminologies
(CDT, place of service) or US Core. Run the HL7 validator for that.

Exit code 0 = every check passed, 1 = a check failed.
"""
import argparse
import json
import sys
import tarfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
I2 = HERE.parent
UC = I2.parent.parent  # .../uc07-pediatric-rootcanal
ROOT = UC.parent.parent  # .../fhir-resources
I6 = UC / "interactions" / "interaction-06"
AS_OF = "2026-07-09"
EPISODE_START = "2026-07-08"
REQUESTED = {"D3320", "D2950", "D2740"}
SHARED = ["patient-joe-castle-payer", "coverage-joe-castle-dentaquest-payer", "org-dentaquest-tx-payer", "org-pediatric-dental-tx-payer",
          "org-restorative-dental-tx-payer", "pract-mary-parker-payer", "pract-max-garcia-payer"]
failures: list[str] = []
passed = 0


def ok(cond, msg):
    global passed
    if cond:
        passed += 1
    else:
        failures.append(msg)
        print("FAIL:", msg)


def load(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def walk(o, fn, path=""):
    if isinstance(o, dict):
        for k, v in o.items():
            fn(k, v, path)
            walk(v, fn, f"{path}.{k}")
    elif isinstance(o, list):
        for x in o:
            walk(x, fn, path)


def idents(res):
    return {(i.get("system"), i.get("value")) for i in res.get("identifier", [])}


# ---- load -----------------------------------------------------------------------------------------------------------
res = {}
for p in sorted(HERE.glob("*.json")):
    if p.name in ("provider-access-bundle.json", "crosswalk.json"):
        continue
    try:
        r = load(p)
    except ValueError as e:
        ok(False, f"{p.name} does not parse: {e}")
        continue
    ok(p.stem == r.get("id"), f"{p.name}: file name should be its id")
    res[f"{r.get('resourceType')}/{r.get('id')}"] = r
ok(len(res) == 10, f"expected 10 payer-side resources, found {len(res)}")
bundle, cw = load(HERE / "provider-access-bundle.json"), load(HERE / "crosswalk.json")
eobs = {k: r for k, r in res.items() if k.startswith("ExplanationOfBenefit/")}
group = res.get("Group/group-restorative-dental-tx-attribution-payer", {})

provider = {}
for p in list(UC.glob("base/*/*.json")) + list(UC.glob("interactions/interaction-0[124]/*.json")) + list((ROOT / "durable").glob("*/*.json")):
    try:
        r = load(p)
    except ValueError:
        continue
    if isinstance(r, dict) and "resourceType" in r and "id" in r and r["resourceType"] != "Bundle":
        provider[f"{r['resourceType']}/{r['id']}"] = r

# ---- 1. ids and references ------------------------------------------------------------------------------------------
for ref, r in res.items():
    ok(r["id"].endswith(("-payer", "-c4bb-basis")), f"{ref}: id should end in -payer (or -c4bb-basis for a claim)")
    ok(ref not in provider, f"{ref}: collides with a provider-side UC07 fixture id")
    ok(bool(r.get("meta", {}).get("lastUpdated")), f"{ref}: meta.lastUpdated is required")
    ok(r["meta"]["lastUpdated"][:10] <= AS_OF, f"{ref}: lastUpdated {r['meta']['lastUpdated']} is after the request ({AS_OF})")
refs = []
for r in res.values():
    walk(r, lambda k, v, _p: refs.append(v) if k == "reference" and isinstance(v, str) else None)
for ref in set(refs):
    ok(ref in res, f"dangling reference: {ref}")

# ---- 2. the same member, coverage, practices and dentists as Interaction 6, at an earlier time ------------------------
for name in SHARED:
    later = load(I6 / f"{name}.json")
    mine = res.get(f"{later['resourceType']}/{name}")
    ok(mine is not None, f"{name}: missing")
    if mine is None:
        continue
    a, b = json.loads(json.dumps(mine)), json.loads(json.dumps(later))
    ok(a["meta"].pop("lastUpdated") < b["meta"].pop("lastUpdated"), f"{name}: must be an earlier version than Interaction 6's")
    ok(a == b, f"{name}: differs from Interaction 6's copy in more than meta.lastUpdated")

# ---- 3. bundle ------------------------------------------------------------------------------------------------------
ok(bundle.get("type") == "transaction", "bundle is not a transaction")
entries = bundle.get("entry", [])
ok(len(entries) == len(res), f"bundle has {len(entries)} entries, folder has {len(res)} resources")
bases = set()
for e in entries:
    r = e["resource"]
    key = f"{r['resourceType']}/{r['id']}"
    ok(e["request"] == {"method": "PUT", "url": key}, f"bundle entry {key}: request must be PUT {key}")
    ok(res.get(key) == r, f"bundle entry {key} differs from its file")
    ok(str(e.get("fullUrl", "")).startswith("https://") and e["fullUrl"].endswith("/" + key), f"bundle entry {key}: fullUrl must be <base>/{key}")
    bases.add(str(e.get("fullUrl", ""))[: -len(key) - 1])
ok(len(bases) == 1, "bundle fullUrls must share one base, so relative references resolve")

# ---- 4. no amounts anywhere -----------------------------------------------------------------------------------------
MONEY_KEYS = {"amount", "total", "unitPrice", "net", "factor", "benefitBalance", "costToBeneficiary"}
for key, r in res.items():
    found = []
    walk(r, lambda k, v, p: found.append(f"{p}.{k}") if k in MONEY_KEYS or (isinstance(v, dict) and "currency" in v) else None)
    ok(not found, f"{key}: Provider Access data must carry no amounts, found {found[:3]}")
    ok("$" not in json.dumps(r), f"{key}: a dollar sign appears in the text")

# ---- 5. the two history claims ----------------------------------------------------------------------------------------
ok(len(eobs) == cw["expectedFindings"]["claimsReturned"] == 2, "expected two history claims")
all_codes, tooth_lines, bitewings = set(), 0, []
for key, e in eobs.items():
    ok(e["meta"]["profile"] == ["http://hl7.org/fhir/us/carin-bb/StructureDefinition/C4BB-ExplanationOfBenefit-Oral-Basis|2.2.0"], f"{key}: must declare the non-financial Oral Basis profile, pinned to 2.2.0")
    ok(e["use"] == "claim" and e["status"] == "active" and e["outcome"] == "complete", f"{key}: must be an adjudicated claim")
    ok(e["patient"]["reference"] == "Patient/patient-joe-castle-payer", f"{key}: wrong patient")
    ok(e["provider"]["reference"].startswith("Practitioner/"), f"{key}: provider must be a Practitioner")
    ok(sum(1 for x in e["insurance"] if x.get("focal")) == 1, f"{key}: exactly one focal insurance")
    ok(not any(x.get("preAuthRef") for x in e["insurance"]), f"{key}: history claims carry no prior authorization")
    recv = next(s["timingDate"] for s in e["supportingInfo"] if s["category"]["coding"][0]["code"] == "clmrecvddate")
    svc = e["billablePeriod"]["start"]
    ok(svc < recv < e["created"][:10] <= e["payment"]["date"] <= e["meta"]["lastUpdated"][:10], f"{key}: dates must run service < received < created <= paid <= last updated")
    ok(svc < EPISODE_START, f"{key}: history must predate the UC07 episode ({EPISODE_START})")
    ok(any("SYNTHETIC" in n["text"] and "invented" in n["text"] for n in e.get("processNote", [])), f"{key}: must say it is synthetic, invented history")
    cats = {c["code"] for a in e["adjudication"] for c in a["category"]["coding"]}
    ok({"renderingnetworkstatus", "benefitpaymentstatus"} <= cats, f"{key}: adjudication needs renderingnetworkstatus and benefitpaymentstatus")
    ok([i["sequence"] for i in e["item"]] == list(range(1, len(e["item"]) + 1)), f"{key}: item sequences must run 1..n")
    for i in e["item"]:
        code = i["productOrService"]["coding"][0]
        ok(code["system"] == "http://www.ada.org/cdt", f"{key} item {i['sequence']}: must be CDT")
        ok(i["servicedDate"] == svc, f"{key} item {i['sequence']}: service date must equal the billable period")
        ok(any(c["code"] == "benefitpaymentstatus" for a in i["adjudication"] for c in a["category"]["coding"]), f"{key} item {i['sequence']}: item.adjudication:benefitpaymentstatus missing")
        all_codes.add(code["code"])
        tooth_lines += 1 if i.get("bodySite") else 0
        if code["code"] == "D0274":
            bitewings.append(svc)
    row = next((h for h in cw["history"] if h["payerEob"] == key), None)
    ok(row is not None and row["serviceDate"] == svc and row["cdtCodes"] == [i["productOrService"]["coding"][0]["code"] for i in e["item"]], f"{key}: crosswalk history row does not match the claim")
    rend = next(c for c in e["careTeam"] if c["role"]["coding"][0]["code"] == "rendering")
    npi = {i["value"] for i in res[rend["provider"]["reference"]]["identifier"] if i.get("system") == "http://hl7.org/fhir/sid/us-npi"}
    ok(row is not None and row["renderingNpi"] in npi, f"{key}: rendering NPI differs from the crosswalk")
ef = cw["expectedFindings"]
ok(not (all_codes & REQUESTED) and set(ef["requestedCodesAbsentFromHistory"]) == REQUESTED, "the requested codes must not appear in the history")
ok(not any(c.startswith(("D3", "D27", "D29")) for c in all_codes) and ef["priorEndodonticOrCrownOrBuildUp"] is False, "the history must hold no endodontic, crown or build-up code")
ok(tooth_lines == ef["claimLinesOnTooth4"] == 0, "no history line may name a tooth (so nothing is on tooth #4)")
ok(bitewings == [ef["lastBitewings"]], "last bitewings date differs from the crosswalk")
ok(ef["priorAuthorizationsReturned"] == 0 and ef["amountsReturned"] is False, "expected findings: no prior authorizations, no amounts")
pa_request = provider.get("Claim/claim-pa-request", {})
ok({c["code"] for i in pa_request.get("item", []) for c in i["productOrService"]["coding"]} == REQUESTED, "the provider-side prior authorization request should ask for exactly the requested codes")

# ---- 6. attribution ---------------------------------------------------------------------------------------------------
ok(group.get("meta", {}).get("profile") == ["http://hl7.org/fhir/us/davinci-pdex/StructureDefinition/pdex-provider-group|2.2.0"], "Group: must declare pdex-provider-group, pinned to 2.2.0")
ok(group.get("type") == "person" and group.get("actual") is True, "Group: type person and actual true are fixed by the profile")
ok(any(c.get("system") == "http://hl7.org/fhir/us/davinci-pdex/CodeSystem/PdexMemberAttributionCS" and c.get("code") == "pdexprovidergroup" for c in group.get("code", {}).get("coding", [])), "Group.code must be pdexprovidergroup")
ok(any(x.get("url") == "http://hl7.org/fhir/us/davinci-atr/StructureDefinition/ext-attributionListStatus" and x.get("valueCode") in ("draft", "open", "final") for x in group.get("extension", [])), "Group: attributionListStatus extension is required")
ok(group.get("managingEntity", {}).get("reference") == "Organization/org-dentaquest-tx-payer", "Group.managingEntity must be the payer")
ch = group.get("characteristic", [])
ok(len(ch) == 1 and ch[0]["code"]["coding"][0]["code"] == "pdexprovidergroup" and ch[0].get("exclude") is False and ch[0].get("valueReference", {}).get("reference") == "Organization/org-restorative-dental-tx-payer",
   "Group.characteristic must name the receiving practice, not excluded")
mem = group.get("member", [])
ok(len(mem) == group.get("quantity") == 1 and mem[0]["entity"]["reference"] == "Patient/patient-joe-castle-payer", "Group must have exactly one member, Joe Castle")
ext = {x["url"].rsplit("/", 1)[1]: x for x in (mem[0].get("extension", []) if mem else [])}
ok(ext.get("ext-attributedProvider", {}).get("valueReference", {}).get("reference") == "Practitioner/pract-max-garcia-payer", "member must be attributed to Dr. Garcia")
ok(ext.get("ext-coverageReference", {}).get("valueReference", {}).get("reference") == "Coverage/coverage-joe-castle-dentaquest-payer", "member must reference the coverage")
at = cw["attribution"]
note = provider.get(at["providerCommunication"], {})
sr = provider.get(at["providerServiceRequest"], {})
ok(note.get("sent", "")[:10] == at["attributedFrom"] == (mem[0]["period"]["start"] if mem else None) == ch[0]["period"]["start"], "attribution must start on the day the referral notice was sent")
ok(any(b.get("reference") == at["providerServiceRequest"] for b in note.get("basedOn", [])), "the referral notice must be based on the referral")
ok((at["referralId"]["system"], at["referralId"]["value"]) in idents(sr), "the referral id in the crosswalk is not on the provider-side referral")
practice_npi = {v for s, v in idents(res.get("Organization/org-restorative-dental-tx-payer", {})) if s == "http://hl7.org/fhir/sid/us-npi"}
ok(at["attributedPracticeNpi"] in practice_npi and ("http://hl7.org/fhir/sid/us-npi", at["attributedPracticeNpi"]) in idents(group) and ("http://hl7.org/fhir/sid/us-npi", at["attributedPracticeNpi"]) in idents(provider.get("Organization/org-restorative-dental-tx", {})),
   "the practice NPI must be the same on the Group, the payer-side practice and the provider-side practice")
ok(("http://hl7.org/fhir/sid/us-npi", at["attributedDentistNpi"]) in idents(res.get("Practitioner/pract-max-garcia-payer", {})) and ("http://hl7.org/fhir/sid/us-npi", at["attributedDentistNpi"]) in idents(provider.get("Practitioner/pract-max-garcia", {})),
   "the dentist NPI must be the same on both sides")
pe = cw["providerEntry"]
ok((pe["member"]["system"], pe["member"]["value"]) in idents(res.get("Patient/patient-joe-castle-payer", {})) and (pe["member"]["system"], pe["member"]["value"]) in idents(provider.get("Patient/patient-joe-castle", {})),
   "the member key the practice uses must be on both Patients")
online = ("https://dentaquest.example.org/fhir/online-id", "DQ-ONLINE-TX-0038211")
ok(json.dumps(online[1]) not in json.dumps(pe), "the provider entry must not use the payer's online member ID")

# ---- 7. crosswalk rows for the shared resources ---------------------------------------------------------------------
covered = set()
for row in cw["resources"]:
    pv, py = provider.get(row["provider"]), res.get(row["payer"])
    ok(pv is not None and py is not None, f"crosswalk: {row['provider']} / {row['payer']} not found")
    if pv is None or py is None:
        continue
    covered.add(row["payer"])
    for m in row["matchOn"]:
        if "identifier" in m:
            k = (m["identifier"]["system"], m["identifier"]["value"])
            ok(k in idents(pv) and k in idents(py), f"{row['payer']}: identifier {k} is not on both sides")
        if "subscriberId" in m:
            ok(pv.get("subscriberId") == py.get("subscriberId") == m["subscriberId"], f"subscriberId differs for {row['payer']}")
ok(covered == {k for k in res if not k.startswith(("ExplanationOfBenefit/", "Group/"))}, "every shared payer-side resource must appear once in the crosswalk")

# ---- 8. durable endpoint ----------------------------------------------------------------------------------------------
ep = provider.get("Endpoint/endpoint-dentaquest-tx-provider-access", {})
ok(ep.get("managingOrganization", {}).get("reference") == "Organization/org-dentaquest-tx" and "Organization/org-dentaquest-tx" in provider, "durable Provider Access endpoint must exist and belong to DentaQuest")
ok("provider-access" in ep.get("address", "") and ep.get("address") != provider.get("Endpoint/endpoint-dentaquest-tx", {}).get("address"), "the Provider Access endpoint must have its own address")

# ---- 9. profile structure against the published packages (optional) -------------------------------------------------
ap = argparse.ArgumentParser()
ap.add_argument("--c4bb", help="path to hl7.fhir.us.carin-bb-2.2.0.tgz")
ap.add_argument("--pdex", help="path to hl7.fhir.us.davinci-pdex-2.2.0.tgz")
args = ap.parse_args()


def required(tg, name, r, key, depth):
    d = json.load(tg.extractfile(f"package/StructureDefinition-{name}.json"))

    def resolve(parents, seg):
        out = []
        for p in parents:
            v = p.get(seg) if isinstance(p, dict) else None
            out += v if isinstance(v, list) else ([v] if v is not None else [])
        return out

    def present(parent, last):
        if last.endswith("[x]"):
            b = last[:-3]
            return any(k.startswith(b) and len(k) > len(b) and k[len(b)].isupper() for k in parent)
        return parent.get(last) not in (None, "", [], {})

    for el in d["snapshot"]["element"]:
        parts = el["id"].split(".")[1:]
        if el.get("min", 0) < 1 or ":" in el["id"] or not parts or len(parts) > depth or parts[-1] in ("id", "modifierExtension"):
            continue
        parents = [r]
        for seg in parts[:-1]:
            parents = resolve(parents, seg)
        for par in parents:
            ok(present(par, parts[-1]), f"{key}: missing required element {el['id']}")


for flag, want, label in ((args.c4bb, "2.2.0", "c4bb"), (args.pdex, "2.2.0", "pdex")):
    if not flag:
        print(f"(profile-structure checks for {label} skipped: pass --{label} <package .tgz>)")
        continue
    tg = tarfile.open(flag)
    ok(json.load(tg.extractfile("package/package.json")).get("version") == want, f"{label} package must be version {want}")
    if label == "c4bb":
        for key, r in res.items():
            prof = next((p for p in r["meta"]["profile"] if "carin-bb" in p), None)
            if prof:
                required(tg, prof.split("|")[0].rsplit("/", 1)[1], r, key, 4)
        for key, e in eobs.items():
            ok(any(c.get("code") == "uc" for i in e["identifier"] for c in i.get("type", {}).get("coding", [])), f"{key}: identifier:uniqueclaimid (type uc) missing")
    else:
        required(tg, "pdex-provider-group", group, "Group", 3)
    print(f"profile-structure checks used {tg.name}")

print(f"\n{passed} checks passed, {len(failures)} failed.")
sys.exit(1 if failures else 0)
