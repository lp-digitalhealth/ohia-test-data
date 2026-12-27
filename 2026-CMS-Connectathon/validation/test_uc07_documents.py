"""UC07: the documents say what the FHIR data says, every link works, and Linda sees the same everywhere."""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CASE = ROOT / "use-cases/UC07-Texas-Medicaid-Pediatric-RootCanal"
OVERVIEW = CASE / "UC07-Texas-Medicaid-Pediatric-RootCanal.md"
SUMMARIES = sorted((CASE / "interactions").glob("uc07-i*.md"))
INDEX = CASE / "interactions/README.md"
GUIDE = ROOT / "companion-guides/UC07-companion-guide.md"
CHECKLIST = ROOT / "companion-guides/UC07-readiness-checklist.md"
MATRIX = ROOT / "companion-guides/stakeholder-matrix.md"
DATA = ROOT / "fhir-resources/purpose-built/uc07-pediatric-rootcanal"
DOCUMENTS = [OVERVIEW, INDEX, GUIDE, CHECKLIST, *SUMMARIES]
MESSAGES = {1: "Joe's referral was sent to Dr. Garcia.",
            2: "Joe's treatment is approved. Appointment July 22 at 9:30.",
            4: "Joe's treatment is complete. Dr. Parker has the report."}


def text(path):
    return path.read_text(encoding="utf-8")


def anchors(path):
    return {re.sub(r"[^\w\- ]", "", h.strip().lower()).replace(" ", "-") for h in re.findall(r"^#+ (.*)$", text(path), re.M)}


class Documents(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        paths = [*DATA.rglob("*.json"), *(ROOT / "fhir-resources/durable").rglob("*.json")]
        cls.data = "\n".join(text(p) for p in DATA.rglob("*.json"))
        cls.ids = {json.loads(text(p)).get("id") for p in paths}

    def test_one_layout(self):
        self.assertEqual(6, len(SUMMARIES))
        self.assertEqual([OVERVIEW.name, "interactions"], sorted(p.name for p in CASE.iterdir()))

    def test_links(self):
        for path in [*DOCUMENTS, MATRIX, DATA / "README.md"]:
            for link in re.findall(r"\]\(([^)\s]+)\)", text(path)):
                if "://" in link:
                    continue
                file, _, anchor = link.partition("#")
                target = path.parent / file if file else path
                with self.subTest(file=path.name, link=link):
                    self.assertTrue(target.exists())
                    if anchor and target.suffix == ".md":
                        self.assertIn(anchor, anchors(target) | set(re.findall(r'<a (?:id|name)="([^"]+)"', text(target))))

    def test_every_date_code_and_identifier_is_in_the_data(self):
        patterns = (r"\b20\d\d-\d\d-\d\d\b", r"\bD\d{4}\b", r"\b(?:TX|REF|PEDDENT|RESTORE|DQ)-[A-Z0-9-]*\d{4}[A-Z0-9-]*\b", r"\b2[19]000\d{5}\b")
        durable = "\n".join(text(p) for p in (ROOT / "fhir-resources/durable").rglob("*.json"))
        for path in DOCUMENTS:
            for value in sorted({v for p in patterns for v in re.findall(p, text(path))}):
                if path == GUIDE and value == "2026-11-30":   # the day of an owner decision
                    continue
                with self.subTest(file=path.name, value=value):
                    self.assertIn(value, self.data + durable)

    def test_the_amounts_are_the_datas(self):
        names = {"submitted": "Charged", "benefit": "Plan's benefit", "discount": "Discount", "paidtoprovider": "Paid", "memberliability": "Linda owes"}
        patient, billing = text(SUMMARIES[5]), text(SUMMARIES[4])
        self.assertIn("| Claim (USD) | " + " | ".join(names.values()) + " |", patient)
        for who, file in (("Dr. Parker", "eob-pediatric-evaluation-c4bb-oral.json"), ("Dr. Garcia", "eob-restorative-treatment-c4bb-oral.json")):
            total = {t["category"]["coding"][0]["code"]: t["amount"]["value"] for t in json.loads(text(DATA / "interactions/interaction-06" / file))["total"]}
            self.assertIn(f"| {who} | " + " | ".join(f"{total[n]:,}" for n in names) + " |", patient)
            self.assertRegex(billing, rf"\| {who} \|.*\| {total['submitted']:,} \|")

    def test_every_file_the_guide_names_exists(self):
        section = text(GUIDE).split("## 4. Resource Index")[1].split("## 5.")[0]
        kinds = {i.split("-")[0] for i in self.ids if i}
        named = {n for n in re.findall(r"`([a-z]+(?:-[a-z0-9]+)+)`", section) if n.split("-")[0] in kinds}
        self.assertGreater(len(named), 60)
        self.assertEqual(set(), named - self.ids)

    def test_linda_sees_the_same_everywhere(self):
        for number, path in enumerate(SUMMARIES, 1):
            self.assertIn(f"uc07-i{number}-", path.name)
            part = text(path).split("## What Linda Sees (patient-facing)")[1].split("\n## ")[0]
            if number in MESSAGES:
                self.assertIn(f'📱 *"{MESSAGES[number]}"*', part)
            else:
                self.assertNotIn("📱", part)
                self.assertNotRegex(part, r"\"Joe")
        for path in (OVERVIEW, INDEX, GUIDE, CHECKLIST):
            for message in MESSAGES.values():
                self.assertIn(message, text(path), path.name)
        self.assertIn('"start": "2026-07-22T09:30:00-05:00"', self.data)

    def test_the_owners_rules(self):
        for path in DOCUMENTS:
            with self.subTest(file=path.name):
                self.assertNotRegex(text(path), r"(?i)urgent|clearance")
                self.assertLessEqual(set(re.findall(r"\b[A-TV-Z]\d\d\.\d{1,4}\b", text(path))), {"J45.909"})   # asthma; no code for a dental finding
                self.assertLessEqual(set(re.findall(r"(?i)\b(?:tooth|teeth) #?(\d+)", text(path))), {"4"})

    def test_times_and_statuses(self):
        """Each time in a summary is in the data. The Task's status in the summary is the one in the file."""
        for number, path in enumerate(SUMMARIES, 1):
            for time in re.findall(r"\b\d\d:\d\d\b", text(path)):
                if (number, time) not in {(1, "10:30"), (2, "08:00"), (2, "09:05")}:   # in the use case only
                    self.assertIn(f"T{time}:00-05:00", self.data, path.name)
            if number in MESSAGES:
                task = json.loads(text(DATA / f"interactions/interaction-0{number}/task-referral.json"))
                row = f"`{task['status']}`, `{task['businessStatus']['coding'][0]['code']}`"
                self.assertIn(row, text(path))

    def test_no_cold_sensitivity(self):
        for path in DOCUMENTS:
            self.assertNotRegex(text(path), r"(?i)\bcold\b", path.name)

    def test_the_matrix_knows_the_data(self):
        rows = [r for r in text(MATRIX).splitlines() if r.startswith("| UC07 |")]
        self.assertEqual(6, len(rows))
        for row in rows:
            self.assertNotIn("not present", row)
        for number in MESSAGES:
            self.assertIn("FHIR Subscriptions", rows[number - 1])


if __name__ == "__main__":
    unittest.main()
