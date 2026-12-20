import unittest
from datetime import date, datetime, timezone, timedelta
from xml.etree import ElementTree as ET
from timeline import render, find_commit_gaps


class AnnualTimelineTests(unittest.TestCase):
    def setUp(self):
        self.year = datetime.now(timezone.utc).year
        self.start = date(self.year, 1, 1)

    def test_months_and_previous_year_filter(self):
        svg = render([
            {"name": "Old project", "start": self.start-timedelta(days=90), "end": self.start-timedelta(days=1)},
            {"name": "Continuing project", "start": self.start-timedelta(days=90), "end": self.start+timedelta(days=10)},
        ])
        ET.fromstring(svg)
        self.assertNotIn("Old project", svg)
        self.assertIn("Continuing project", svg)
        self.assertIn("Jan", svg)
        self.assertIn("Dec", svg)
        self.assertIn("L196", svg)

    def test_gap_threshold_and_duplicates(self):
        a = self.start
        b = a+timedelta(days=29)
        c = b+timedelta(days=30)
        self.assertEqual(find_commit_gaps([c, a, b, b]), [(b, c)])

    def test_release_labels_and_same_day_group(self):
        when = self.start+timedelta(days=20)
        project = {"name": "Test & project", "start": self.start, "end": when,
                   "releases": [{"date": when, "tag": tag} for tag in ["v1.0.0", "v1.0.1", "v1.0.2"]]}
        for theme in ("dark", "light"):
            svg = render([project], theme)
            root = ET.fromstring(svg)
            ns = {"s": "http://www.w3.org/2000/svg"}
            labels = [e for e in root.findall(".//s:text", ns) if e.text in ("v1.0.0", "v1.0.1", "v1.0.2") or any(c.tail in ("v1.0.0", "v1.0.1", "v1.0.2") for c in e)]
            self.assertEqual(len(labels), 3)
            self.assertEqual(len({e.attrib["y"] for e in labels}), 3)
            self.assertIn("v1.0.0, v1.0.1, v1.0.2", svg)

    def test_gap_pattern(self):
        a = self.start
        b = a+timedelta(days=45)
        svg = render([{"name": "Gap", "start": a, "end": b, "commit_gaps": [(a,b)]}])
        ET.fromstring(svg)
        self.assertIn("No commits: ", svg)


if __name__ == "__main__":
    unittest.main()
