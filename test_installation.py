"""Check that the installation paths agree and the documented option works."""
import json
import os
from pathlib import Path
import re
import tempfile
import unittest
from unittest.mock import patch
from datetime import date
from xml.etree import ElementTree

import timeline


ROOT = Path(__file__).parent


class InstallationTests(unittest.TestCase):
    def test_stable_action_references_match(self):
        def references(path):
            text = (ROOT / path).read_text(encoding="utf-8")
            return set(re.findall(r"gunmin20/git-timeline@(v\d+\.\d+\.\d+)\b", text))

        stable = references("examples/use-gittimeline.example.yml")
        self.assertEqual(len(stable), 1)
        for path in ("docs/index.html", "README.md", "docs/README.ko.md", "docs/guide.md"):
            with self.subTest(path=path):
                self.assertEqual(references(path), stable)

    def test_no_development_action_pins_in_installation_paths(self):
        for path in ("docs/index.html", "docs/guide.md", "examples/use-gittimeline.example.yml"):
            with self.subTest(path=path):
                self.assertNotRegex((ROOT / path).read_text(encoding="utf-8"),
                                    r"gunmin20/git-timeline@(?!v\d+\.\d+\.\d+\b)")

    def test_earlier_project_guide_config_through_cli(self):
        guide = (ROOT / "docs/guide.md").read_text(encoding="utf-8")
        section = guide.split("## Keep earlier projects\n", 1)[1].split("\n## ", 1)[0]
        snippet = section.split("```json", 1)[1].split("```", 1)[0]
        config = json.loads(snippet)
        self.assertIs(config["keep_past_projects"], True)
        projects = [dict(name="Earlier", start=date(2026, 3, 1), end=date(2026, 12, 30))]
        with tempfile.TemporaryDirectory() as directory, patch.dict(os.environ, clear=True):
            path = Path(directory) / "config.json"
            output = Path(directory) / "timeline.svg"
            argv = ["timeline.py", "example", "--config", str(path), "--output", str(output)]
            for options, visible in (({}, False), (config, True)):
                path.write_text(json.dumps(dict(options, start_year=2027)), encoding="utf-8")
                with patch("sys.argv", argv), patch.object(timeline, "collect", return_value=projects):
                    timeline.main()
                text = "".join(ElementTree.parse(output).getroot().itertext())
                self.assertEqual("Earlier" in text, visible)
                self.assertEqual("Last activity · 2026-12-30" in text, visible)
