"""Public filter settings must not require confidential repository names."""
from contextlib import redirect_stderr
from datetime import date
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import timeline


class PrivateFilterTests(unittest.TestCase):
    def setUp(self):
        self.hidden = dict(name="internal-a", private=True, private_alias="Studio Alpha",
                           start=date(2026, 1, 1), end=date(2026, 5, 1))
        self.projects = [dict(name="demo"), self.hidden, dict(name="other")]

    def test_mixed_allowlist(self):
        rows = timeline.configure(self.projects, {"include": ["DEMO", "studio ALPHA"]})
        self.assertEqual([p["name"] for p in rows], ["demo", "Studio Alpha"])

    def test_exclusion_wins_for_both_identifiers(self):
        for selected, excluded in [("internal-a", "Studio Alpha"), ("Studio Alpha", "internal-a")]:
            self.assertEqual(timeline.configure(self.projects, {"include": [selected],
                                                               "exclude": [excluded]}), [])

    def test_real_name_remains_supported(self):
        rows = timeline.configure(self.projects, {"include": ["INTERNAL-A"]})
        self.assertEqual([p["name"] for p in rows], ["Studio Alpha"])

    def test_alias_cannot_expand_existing_public_selection(self):
        self.hidden["private_alias"] = "Demo"
        with redirect_stderr(io.StringIO()):
            rows = timeline.configure(self.projects, {"include": ["demo"]})
        self.assertEqual([p["name"] for p in rows], ["demo"])

    def test_duplicate_alias_does_not_select_either_private_project(self):
        self.projects.append(dict(self.hidden, name="internal-b", private_alias="studio alpha"))
        log = io.StringIO()
        with redirect_stderr(log):
            rows = timeline.configure(self.projects, {"include": ["Studio Alpha"]})
        self.assertEqual(rows, [])
        self.assertIn("Warning", log.getvalue())
        self.assertNotIn("internal-", log.getvalue())

    def test_cli_and_json_filters_intersect_without_leaking_names(self):
        with tempfile.TemporaryDirectory() as directory:
            config = Path(directory) / "config.json"
            svg = Path(directory) / "output.svg"
            config.write_text(json.dumps(dict(include=["Studio Alpha", "demo"], start_year=2026)),
                              encoding="utf-8")
            argv = ["timeline.py", "example", "--include", "STUDIO ALPHA", "other",
                    "--config", str(config), "--output", str(svg), "--releases"]
            with patch.dict(os.environ, clear=True), patch("sys.argv", argv), \
                    patch.object(timeline, "collect", return_value=[dict(name="demo"), dict(name="other")]), \
                    patch.object(timeline, "collect_selected_private", return_value=[self.hidden]), \
                    patch.object(timeline, "api") as api:
                timeline.main()
                api.assert_not_called()
            result = svg.read_text(encoding="utf-8")
            self.assertIn("Studio Alpha", result)
            for name in ("internal-a", "demo", "other"):
                self.assertNotIn(name, result)
