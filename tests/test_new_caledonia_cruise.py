"""Check the scope of the New Caledonia cruise exemption for both residence cards."""
import json
import unittest
from pathlib import Path
from urllib.parse import urlsplit


DATA = Path(__file__).resolve().parents[1] / "data" / "document-privileges"


class NewCaledoniaCruiseTests(unittest.TestCase):
    def test_residence_cards_only_cover_the_port_call(self):
        for filename, card in (("CANADA-pr", "Canadian PR card"), ("US-green-card", "US Green Card")):
            with self.subTest(document=filename):
                data = json.loads((DATA / f"{filename}.json").read_text(encoding="utf-8"))
                entries = data["unlocks"]
                self.assertEqual(data["totalUnlocked"], len(entries))
                matches = [item for item in entries if item["country"] == "NC"]
                self.assertEqual(len(matches), 1, "Expected a single New Caledonia record")
                entry = matches[0]
                self.assertEqual(entry["destinationType"], "territory")
                self.assertEqual(entry["accessType"], "visa_free")
                self.assertFalse(entry["visaOnArrival"])
                self.assertFalse(entry["evisaRequired"])
                self.assertIn(card, entry["conditions"])
                for term in ("cruise", "port call", "readmission"):
                    self.assertIn(term, entry["conditions"].lower())
                # The ship's departure ends this permission. A fixed day count can overstate it.
                self.assertIn("port call", entry["stayDeadline"].lower())
                self.assertNotIn("maxStayDays", entry)
                source = entry["source"]
                self.assertEqual(urlsplit(source["url"]).hostname, "www.nouvelle-caledonie.gouv.fr")
                self.assertTrue(source["governmentDomain"])
                self.assertIn("Canada" if filename == "CANADA-pr" else "Etats-Unis", source["exactQuote"])

    def test_green_card_coverage_counts_territories_separately(self):
        data = json.loads((DATA / "US-green-card.json").read_text(encoding="utf-8"))
        territories = sum(item.get("destinationType") == "territory" for item in data["unlocks"])
        self.assertEqual(data["coverage"]["territoryDestinationCount"], territories)


if __name__ == "__main__":
    unittest.main()
