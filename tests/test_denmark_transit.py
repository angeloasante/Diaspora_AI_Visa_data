"""Keep the Danish airport exemption separate from visitor admission."""

import json
from pathlib import Path
import unittest


DATA = Path(__file__).resolve().parents[1] / "data" / "document-privileges"


class DenmarkTransitTests(unittest.TestCase):
    def test_airside_exemption_for_permanent_residents(self):
        for filename, document in (("CANADA-pr.json", "PR card"),
                                   ("US-green-card.json", "I-551")):
            with self.subTest(filename=filename):
                data = json.loads((DATA / filename).read_text(encoding="utf-8"))
                entries = data["unlocks"]
                matches = [item for item in entries if item["country"] == "DK"]
                self.assertEqual(len(matches), 1)
                entry = matches[0]
                self.assertTrue(entry["transitOnly"])
                self.assertEqual(entry["accessType"], "transit_only")
                self.assertEqual(entry["maxStayDays"], 0)
                self.assertFalse(entry["visaOnArrival"])
                self.assertFalse(entry["evisaRequired"])
                self.assertIn(document, entry["conditions"])
                self.assertIn("unconditional readmission", entry["conditions"])
                self.assertIn("international transit area", entry["conditions"])
                self.assertEqual(data["totalUnlocked"], len(entries))
                if "coverage" in data:
                    count = sum(bool(item.get("transitOnly")) for item in entries)
                    self.assertEqual(data["coverage"]["transitOnlyDestinationCount"], count)


if __name__ == "__main__":
    unittest.main()
