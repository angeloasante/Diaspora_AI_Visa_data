"""Check UK Standard Visitor passport validity independently of visa duration."""
import json
from pathlib import Path
import unittest


class StandardVisitorPassportTests(unittest.TestCase):
    def test_whole_stay_without_fixed_month_buffer(self):
        directory = Path(__file__).resolve().parents[1] / "data/passport-requirements"
        for origin in ("AO", "MZ", "ZW"):
            with self.subTest(origin=origin):
                data = json.loads((directory / f"{origin}.json").read_text(encoding="utf-8"))
                route, = (r for r in data["routes"] if r["to"]["code"] == "GB")
                passport = route["documents"]["passport"]
                self.assertEqual(passport["minimumValidityMonths"], 0)
                self.assertIs(passport["validForEntireStayRequired"], True)
                self.assertIn("whole of your stay", passport["source"]["exactQuote"])
