import unittest
from datetime import date
from xml.etree import ElementTree
from unittest.mock import patch
from timeline import render, collect, configure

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

if __name__ == "__main__":
    unittest.main()
