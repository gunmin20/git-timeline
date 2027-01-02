import unittest
from datetime import date, datetime, timezone, timedelta
from xml.etree import ElementTree as ET
from timeline import render, find_commit_gaps


class AnnualTimelineTests(unittest.TestCase):
    def test_keep_past_projects_without_inventing_january_activity(self):
        bounds = date(2027, 1, 1), date(2028, 1, 1)
        previous = dict(start=date(2026, 7, 28), end=date(2026, 12, 30))
        projects = [dict(previous, name="Camera", private=True),
                    dict(previous, name="Timeline"),
                    dict(name="Future", start=bounds[1], end=bounds[1])]
        self.assertNotIn("Camera", render(projects, bounds=bounds))
        for theme in ("dark", "light"):
            svg = render(projects, theme, bounds=bounds, keep_past_projects=True,
                         show_private_badge=True, show_commit_gaps=False)
            ET.fromstring(svg)
            self.assertIn("Camera", svg)
            self.assertIn("Timeline", svg)
            self.assertIn("Private", svg)
            self.assertIn(">Jan<", svg)
            self.assertNotIn("Future", svg)
            self.assertEqual(svg.count("Last activity · 2026-12-30"), 2)
            self.assertNotIn("2026-07-28 to", svg)
            active = [dict(previous, name="Timeline", end=bounds[0])]
            svg = render(active, theme, bounds=bounds, keep_past_projects=True)
            self.assertIn("2026-07-28 to 2027-01-01", svg)
            self.assertNotIn("Last activity", svg)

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
                   "releases": [{"date": when, "tag": tag, "published_at": f"{when}T{hour:02d}:00:00Z"}
                                for tag, hour in [("stable", 18), ("zeta", 10), ("alpha", 8)]]}
        for theme in ("dark", "light"):
            svg = render([project], theme)
            ET.fromstring(svg)
            self.assertIn(">stable +2</text>", svg)
            self.assertIn(f"stable ({when}), zeta ({when}), alpha ({when})", svg)
            self.assertNotIn(">zeta</text>", svg)

    def test_dense_release_labels_are_bounded(self):
        releases = [dict(date=self.start+timedelta(days=i), tag="long-build-" + str(i)) for i in range(30)]
        project = dict(name="Dense", start=self.start, end=self.start+timedelta(days=30), releases=releases)
        root = ET.fromstring(render([project]))
        labels = [e for e in root.iter("{http://www.w3.org/2000/svg}text") if any((c.tail or "").startswith("long-build-") for c in e)]
        self.assertLessEqual(len({e.get("y") for e in labels}), 2)
        self.assertIn(">long-build-29 +7</text>", render([project]))

    def test_long_unicode_tag_preserves_count(self):
        releases = [dict(date=self.start, tag="更新"*80, published_at="2026-01-01T12:00:00Z"), dict(date=self.start, tag="old")]
        svg = render([dict(name="Long", start=self.start, end=self.start, releases=releases)])
        self.assertIn("... +1</text>", svg)
        self.assertIn("更新"*80, svg)

    def test_nearby_markers_cluster_without_chaining(self):
        releases = [dict(date=self.start+timedelta(days=i), tag=f"build-{i}") for i in (0, 7, 14)]
        svg = render([dict(name="Cluster", start=self.start, end=self.start+timedelta(days=14), releases=releases)])
        self.assertIn(">build-14 +1</text>", svg)
        self.assertIn(">build-0</text>", svg)
        self.assertIn(f"build-7 ({self.start+timedelta(days=7)})", svg)

    def test_today_label_clearance(self):
        today = datetime.now(timezone.utc).date()
        for theme in ("dark", "light"):
            tag = "v1.1.4"
            root = ET.fromstring(render([dict(name="Today release", start=today, end=today,
                releases=[dict(date=today, tag=tag)])], theme))
            ns = {"s": "http://www.w3.org/2000/svg"}
            tx = float(root.find(".//s:line[@id='today-marker']", ns).get("x1"))
            label = next(e for e in root.findall(".//s:text", ns) if e.text == tag)
            self.assertEqual(label.get("font-size"), "11")
            anchor = label.get("text-anchor")
            self.assertIn(anchor, ("start", "end"))
            edge = float(label.get("x"))
            other = edge + len(tag)*7 * (1 if anchor == "start" else -1)
            left, right = sorted((edge, other))
            self.assertGreaterEqual(max(left-tx, tx-right), 5.9)
            self.assertIsNotNone(root.find(".//s:rect[@class='today-break']", ns))

    def test_gap_pattern(self):
        a = self.start
        b = a+timedelta(days=45)
        svg = render([{"name": "Gap", "start": a, "end": b, "commit_gaps": [(a,b)]}])
        ET.fromstring(svg)
        self.assertIn("No commits: ", svg)


if __name__ == "__main__":
    unittest.main()
