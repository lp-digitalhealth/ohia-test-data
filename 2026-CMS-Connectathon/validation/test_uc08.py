"""UC08: the dentist returns an oral evaluation. The old word stands in no name, id or text."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UC08 = [p for p in ROOT.rglob("*") if "uc08" in str(p.relative_to(ROOT)).lower() and p.name != "test_uc08.py" and "__pycache__" not in p.parts]
LINK = re.compile(r"\]\(([^)#\s]+)[^)]*\)")


class OralEvaluation(unittest.TestCase):
    def test_no_clearance(self):
        self.assertGreater(len(UC08), 100)
        for path in UC08:
            with self.subTest(path=str(path.relative_to(ROOT))):
                self.assertNotIn("clearance", str(path.relative_to(ROOT)).lower())
                if path.suffix in (".json", ".md"):
                    self.assertNotIn("clearance", path.read_text(encoding="utf-8").lower())

    def test_links(self):
        for path in [p for p in UC08 if p.suffix == ".md"] + [ROOT / "360x" / "README.md"]:
            for link in LINK.findall(path.read_text(encoding="utf-8")):
                if "://" not in link and not link.startswith("mailto:"):
                    with self.subTest(file=path.name, link=link):
                        self.assertTrue((path.parent / link).exists())


if __name__ == "__main__":
    unittest.main()
