"""Exercise the same CLI entry point as the Action without network access."""
from datetime import date, datetime, timezone
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from xml.etree import ElementTree as ET

import timeline


class RolloverTests(unittest.TestCase):
    def generate(self, year=2027, config=None, args=()):
        def project(name, last, **extra):
            return dict(name=name, start=date(2024, 1, 1), end=last, **extra)

        public = [
            project("Early", date(2026, 1, 1)),
            project("Late", date(2026, 12, 31)),
            project("Older", date(2025, 12, 31)),
            project("Active", date(2027, 1, 1)),
            dict(name="Future", start=date(2029, 1, 1), end=date(2029, 1, 1)),
        ]
        private = [project("internal-name", date(2024, 2, 29), private=True,
                           private_alias="Prototype")]
        with tempfile.TemporaryDirectory() as root, patch.dict(os.environ, clear=True):
            path = Path(root) / "config.json"
            path.write_text(json.dumps({"show_commit_gaps": False, **(config or {})}))
            output = Path(root) / "timeline.svg"
            argv = ["timeline.py", "example", "--config", str(path), "--output", str(output), *args]
            with patch("sys.argv", argv), patch.object(timeline, "datetime") as clock, \
                    patch.object(timeline, "api", side_effect=AssertionError("Unexpected history request")), \
                    patch.object(timeline, "collect", return_value=public), \
                    patch.object(timeline, "collect_selected_private", return_value=private):
                clock.now.return_value = datetime(year, 1, 1, tzinfo=timezone.utc)
                timeline.main()
            svg = output.read_text(encoding="utf-8")
            self.assertNotIn("internal-name", svg)
            rows = {node.text for node in ET.fromstring(svg).iter("{http://www.w3.org/2000/svg}tspan")}
            return rows, svg

    def test_automatic_annual_window(self):
        for theme in ("dark", "light"):
            rows, svg = self.generate(config={"theme": theme})
            self.assertEqual(rows, {"Early", "Late", "Active", "Prototype"})
            self.assertEqual(svg.count("Last activity ·"), 3)
            self.assertNotIn("to 2026-", svg)
            self.assertIn(">Jan<", svg)
            self.assertIn(">Dec<", svg)
        self.assertEqual(self.generate(2028)[0], {"Active", "Prototype"})

    def test_explicit_selections_survive(self):
        self.assertEqual(self.generate(config={"include": ["OLDER"]})[0], {"Older"})
        self.assertEqual(self.generate(args=["--include", "Older"])[0], {"Older"})
        rows, _ = self.generate(config={"projects": {"OLDER": {"name": "Pinned"}},
                                       "exclude": ["Early", "Prototype"]})
        self.assertEqual(rows, {"Pinned", "Late", "Active"})

    def test_explicit_boolean_takes_precedence(self):
        self.assertEqual(self.generate(config={"keep_past_projects": False, "include": ["Older"]})[0], set())
        self.assertEqual(self.generate(config={"keep_past_projects": True, "exclude": ["Late"]})[0],
                         {"Early", "Older", "Active", "Prototype"})
        with self.assertRaises(SystemExit), patch("sys.stderr"):
            self.generate(config={"keep_past_projects": None})

    def test_manual_end_date_and_no_history_queries_for_past_rows(self):
        rows, svg = self.generate(config={
            "exclude": ["Early", "Late", "Older", "Future"],
            "projects": {"Active": {"end": "2025-02-01"}},
            "show_commit_gaps": True,
            "show_commit_density": True,
            "show_private_badge": True,
        })
        self.assertEqual(rows, {"Active", "Prototype"})
        self.assertIn("Last activity · 2025-02-01", svg)
        self.assertIn("Last activity · 2024-02-29", svg)
        self.assertIn("Private", svg)

    def test_fixed_windows_stay_strict(self):
        for config in ({"start_year": 2027}, {"period": "multi-year", "start_year": 2027, "end_year": 2028}):
            self.assertEqual(self.generate(config=config)[0], {"Active"})
