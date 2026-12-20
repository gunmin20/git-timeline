import unittest
from datetime import date
from xml.etree import ElementTree
from unittest.mock import patch
from timeline import render, collect, configure, add_releases, collect_selected_private

class TimelineTests(unittest.TestCase):
    def test_empty(self):
        self.assertIn("No matching", render([]))
        ElementTree.fromstring(render([]))

    def test_escape(self):
        p = {"name": "A&B", "start": date(2026,1,1), "end": date(2026,2,1)}
        for theme in ("light", "dark"):
            svg = render([p], theme)
            self.assertIn("A&amp;B", svg)
            self.assertIn('id="today-marker"', svg)
            self.assertIn("Today", svg)
            self.assertIn('text-anchor="start"', svg)
            self.assertIn('text-anchor="end"', svg)
            ElementTree.fromstring(svg)


    def test_short_project_bar_has_minimum_width(self):
        today = date.today()
        project = {"name": "tiny", "start": today, "end": today}
        svg = render([project])
        self.assertIn('width="5.0" height="16"', svg)
        ElementTree.fromstring(svg)

    def test_today_label_stays_inside_right_edge(self):
        today = date.today()
        project = {"name": "recent", "start": today, "end": today}
        svg = render([project])
        self.assertIn('id="today-marker"', svg)
        self.assertIn('>Today</text>', svg)

    @patch("timeline.api")
    def test_private_and_forks_excluded(self, api):
        base = {"name":"demo","private":False,"fork":False,"size":1,"created_at":"2026-01-01","pushed_at":"2026-02-01","archived":False}
        api.return_value = [base, dict(base, private=True), dict(base, fork=True)]
        self.assertEqual(len(collect("demo")), 1)

    def test_configuration(self):
        projects = [{"name": "demo"}, {"name": "other"}]
        result = configure(projects, {"include": ["DEMO"], "projects": {"demo": {"name": "My Project", "status": "released"}}})
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["name"], "My Project")
        self.assertEqual(result[0]["color"], "#3fb950")
        self.assertEqual(configure(projects, {"exclude": ["demo"]})[0]["name"], "other")


    def test_manual_project_dates(self):
        projects = [{"name": "demo", "start": date(2026, 1, 1), "end": date(2026, 2, 1)}]
        result = configure(projects, {"projects": {"demo": {"start": "2025-12-15", "end": "2026-03-01"}}})
        self.assertEqual(result[0]["start"], date(2025, 12, 15))
        self.assertEqual(result[0]["end"], date(2026, 3, 1))
        self.assertTrue(result[0]["manual_dates"])

    def test_invalid_manual_project_dates(self):
        projects = [{"name": "demo", "start": date(2026, 1, 1), "end": date(2026, 2, 1)}]
        for settings in ({"start": "not-a-date"}, {"end": "2025-12-01"}):
            with self.assertRaises(ValueError):
                configure(projects, {"projects": {"demo": settings}})

    def test_invalid_configuration(self):
        for config in ({"include": "demo"}, {"projects": {"demo": {"color": 'red"'}}}, {"projects": {"demo": {"status": "unknown"}}}):
            with self.assertRaises(ValueError):
                configure([{"name": "demo"}], config)

    @patch("timeline.api")
    def test_releases(self, api):
        api.return_value = [
            {"draft": False, "published_at": "2026-02-01", "tag_name": "v1&2", "prerelease": False},
            {"draft": True, "published_at": None, "tag_name": "draft", "prerelease": True},
        ]
        projects = configure([{"name": "demo", "start": date(2026,1,1), "end": date(2026,2,1)}], {"projects": {"demo": {"name": "Display"}}})
        add_releases("owner", projects)
        self.assertIn("/demo/releases", api.call_args.args[0])
        self.assertEqual(projects[0]["status"], "released")
        self.assertEqual(len(projects[0]["releases"]), 1)
        svg = render(projects)
        self.assertIn("v1&amp;2", svg)
        ElementTree.fromstring(svg)

    @patch("timeline.api")
    def test_private_opt_in(self, api):
        self.assertEqual(collect_selected_private("owner", {}), [])
        api.assert_not_called()
        with patch.dict("os.environ", {"TIMELINE_PRIVATE_TOKEN": ""}):
            with self.assertRaises(ValueError):
                collect_selected_private("owner", {"private_projects": {"secret-repo": "Public Alias"}})
        api.return_value = {"private": True, "fork": False, "size": 1, "created_at": "2026-01-01", "pushed_at": "2026-02-01", "archived": False}
        with patch.dict("os.environ", {"TIMELINE_PRIVATE_TOKEN": "test"}):
            projects = configure(collect_selected_private("owner", {"private_projects": {"secret-repo": "Public Alias"}}), {})
        api.assert_called_once_with("repos/owner/secret-repo", private=True)
        add_releases("owner", projects)
        self.assertEqual(api.call_count, 1)
        svg = render(projects)
        self.assertIn("Public Alias", svg)
        self.assertNotIn("secret-repo", svg)

if __name__ == "__main__":
    unittest.main()
