"""US Core 6.1.0 has a profile for MedicationRequest and none for MedicationStatement. No document may say it has one."""
import re
import unittest
import validate as v

DOCS = v.DATA.parent
CLAIM = re.compile(r"\| `MedicationStatement` \| US Core|US Core(?: only)?\*{0,2} \([^)]*MedicationStatement")

class MedicationStatement(unittest.TestCase):
    def test_no_document_calls_it_us_core(self):
        files = [p for folder in ("use-cases", "companion-guides") for p in (DOCS / folder).rglob("*.md")]
        self.assertGreater(len(files), 10)
        self.assertEqual([], [p.name for p in files if CLAIM.search(p.read_text(encoding="utf-8"))])

if __name__ == "__main__":
    unittest.main()
