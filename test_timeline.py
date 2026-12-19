import unittest
from datetime import date
from xml.etree import ElementTree
from unittest.mock import patch
from timeline import render, collect, configure, add_releases

class TimelineTests(unittest.TestCase):
    def test_empty(self):
        self.assertIn("No matching", render([]))
        ElementTree.fromstring(render([]))

    def test_escape(self):
        p = {"name": "A&B", "start": date(2026,1,1), "end": date(2026,2,1)}
        for theme in ("light", "dark"):
            svg = render([p], theme)
            self.assertIn("A&amp;B", svg)
            ElementTree.fromstring(svg)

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

if __name__ == "__main__":
    unittest.main()
