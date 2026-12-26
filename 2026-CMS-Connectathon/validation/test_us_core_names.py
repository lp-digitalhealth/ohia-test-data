"""US Core 6.1.0 has no profile for MedicationStatement, Consent or Flag. No table or list may say it has one."""
import re
import unittest
import validate as v

DOCS = v.DATA.parent
NAMES = "(?:MedicationStatement|Consent|Flag)"
CLAIM = re.compile(rf"\| `{NAMES}` \| US Core|US Core(?: only)?\*{{0,2}} \([^)]*\b{NAMES}\b")

class UsCoreNames(unittest.TestCase):
    def test_no_document_names_a_profile_that_does_not_exist(self):
        files = [p for folder in ("use-cases", "companion-guides") for p in (DOCS / folder).rglob("*.md")]
        self.assertGreater(len(files), 10)
        self.assertEqual([], [p.name for p in files if CLAIM.search(p.read_text(encoding="utf-8"))])

if __name__ == "__main__":
    unittest.main()
