"""Validate configuration before network access or changes to existing SVGs."""
from contextlib import redirect_stderr, redirect_stdout
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import timeline


class ValidationTests(unittest.TestCase):
    def run_cli(self, config, *, offline=False, env=None, valid=False):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "config.json"
            output = Path(root) / "timeline.svg"
            path.write_text(config if isinstance(config, str) else json.dumps(config), encoding="utf-8")
            output.write_text("previous SVG", encoding="utf-8")
            argv = ["timeline.py", "demo", "--config", str(path), "--output", str(output), "--releases"]
            if offline:
                argv.append("--validate-config")
            log = io.StringIO()
            with patch("sys.argv", argv), patch.dict(os.environ, env or {}, clear=True), \
                    patch.object(timeline, "api", side_effect=AssertionError("Unexpected GitHub request")), \
                    redirect_stdout(log), redirect_stderr(log):
                if valid:
                    timeline.main()
                else:
                    with self.assertRaises(SystemExit) as failure:
                        timeline.main()
                    self.assertEqual(failure.exception.code, 2)
            self.assertEqual(output.read_text(encoding="utf-8"), "previous SVG")
            return log.getvalue()

    def test_invalid_options_fail_before_discovery(self):
        for config in ({"period": "year"}, {"start_year": False}, {"include": [" "]},
                       {"exclude": "demo"}, {"inactivity_days": 367}, {"density_style": []},
                       {"keep_past_projects": None}, {"show_commit_density": "false"},
                       {"theme": "purple"}, {"show_release_markers": 1}):
            with self.subTest(config=config):
                self.run_cli(config)

    def test_unknown_settings_and_misspellings(self):
        self.assertIn("Did you mean 'exclude'", self.run_cli({"exlcude": ["demo"]}))
        self.assertIn("Did you mean 'start'", self.run_cli({"projects": {"demo": {"strat": "bad"}}}))

    def test_overrides_are_checked_even_if_excluded(self):
        for settings in ({"start": "2026-02-30"}, {"end": "2026-01-01", "start": "2026-02-01"},
                         {"name": ""}, {"status": "invalid"}, {"color": "red"}, []):
            self.assertIn("entry #1", self.run_cli({"projects": {"demo": settings}, "exclude": ["demo"]}))

    def test_duplicate_keys(self):
        for raw in ('{"theme":"light","theme":"dark"}', '{"projects":{"demo":{"name":"x","name":"y"}}}'):
            self.assertIn("duplicate JSON key", self.run_cli(raw))
        self.assertIn("duplicate repository", self.run_cli({"projects": {"Demo": {}, "demo": {}}}))

    def test_invalid_private_mapping_logs_no_values(self):
        for raw in ('{"internal-demo":"private alias",}', '{"internal-demo":""}',
                    '{"internal-demo":"private alias","internal-demo":"other"}'):
            text = self.run_cli({}, env={"TIMELINE_PRIVATE_PROJECTS": raw})
            self.assertNotIn("internal-demo", text)
            self.assertNotIn("private alias", text)

    def test_offline_mode_accepts_valid_legacy_settings_without_token(self):
        config = {"private_projects": {"internal-demo": "Studio"}, "exclude": [],
                  "projects": {"demo": {"start": "2024-02-29", "status": "released", "color": "#012abc"}}}
        text = self.run_cli(config, offline=True, valid=True)
        self.assertIn("Configuration valid", text)
        self.assertNotIn("internal-demo", text)

    def test_malformed_json_reports_location(self):
        self.assertIn("line 2, column", self.run_cli('{\n"theme":}', offline=True))
