"""Regression checks for the short-stay Monaco record in SCHENGEN-visa.json."""
import json
import unittest
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit


class SchengenMonacoTests(unittest.TestCase):
    def test_monaco_short_stay_uses_the_existing_visa(self):
        path = Path(__file__).resolve().parents[1] / "data/document-privileges/SCHENGEN-visa.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        routes = data["unlocks"]
        self.assertEqual(data["totalUnlocked"], len(routes))
        monaco = [r for r in routes if r["country"] == "MC"]
        self.assertEqual(len(monaco), 1, "Expected one Monaco short-stay entry")
        entry = monaco[0]
        self.assertEqual(entry["countryName"], "Monaco")
        self.assertFalse(entry["visaOnArrival"])
        self.assertFalse(entry["evisaRequired"])
        self.assertEqual(entry["maxStayDays"], 90)
        # A visa authorising fewer days still limits the visit.
        limits = entry["conditions"].lower()
        for term in ("valid", "schengen", "short-stay", "type c", "90", "180", "remaining"):
            with self.subTest(limit=term):
                self.assertRegex(limits, rf"\b{term}\b")
        self.assertIn("Monaco", entry["source"]["exactQuote"])
        for key in ("source", "staySource"):
            with self.subTest(source=key):
                source = entry[key]
                url = urlsplit(source["url"])
                self.assertEqual((url.scheme, url.hostname), ("https", "france-visas.gouv.fr"))
                self.assertTrue(source["governmentDomain"])
                self.assertEqual(source["confidence"], "verified")
                checked = date.fromisoformat(source["accessedDate"])
                self.assertLessEqual(checked, date.fromisoformat(entry["lastUpdated"]))


if __name__ == "__main__":
    unittest.main()
