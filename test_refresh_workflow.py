"""Exercise the exported workflow's commit step against a temporary local remote."""
import os
from pathlib import Path
import subprocess
import tempfile
import textwrap
import unittest


class RefreshWorkflowTests(unittest.TestCase):
    def test_marked_readme_updates_only_when_needed(self):
        example = Path(__file__).parent / "examples/use-gittimeline.example.yml"
        script = textwrap.dedent(example.read_text().split("run: |\n")[-1])
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            work = root / "work"
            work.mkdir()

            def git(*args):
                return subprocess.check_output(["git", *args], cwd=work, text=True,
                                               stderr=subprocess.PIPE).strip()

            git("init", "-b", "main")
            git("init", "--bare", str(root / "remote"))
            git("remote", "add", "origin", str(root / "remote"))
            git("config", "user.name", "Test")
            git("config", "user.email", "test@example.org")
            git("config", "push.autoSetupRemote", "true")
            prefix = "![Project Development Timeline](https://raw.githubusercontent.com/demo/demo/"
            unmarked = prefix + "main/timeline.svg)\r\n"
            marked = unmarked.rstrip() + " <!-- gittimeline -->\r\n"
            readme = work / "README.md"
            readme.write_bytes((unmarked + marked).encode())
            svg = work / "timeline.svg"
            svg.write_text("first")
            git("add", ".")
            git("commit", "-m", "Initial")
            for body in ("first", "second"):
                svg.write_text(body)
                for repeat in range(2):
                    before = git("rev-parse", "HEAD")
                    subprocess.run(["bash", "-eo", "pipefail", "-c", script], cwd=work,
                                   env=dict(os.environ, GITHUB_REPOSITORY="demo/demo"),
                                   check=True, capture_output=True)
                    revision = git("log", "-1", "--format=%H", "--", "timeline.svg")
                    expected = unmarked + marked.replace("/main/", f"/{revision}/")
                    self.assertEqual(readme.read_bytes(), expected.encode())
                    self.assertEqual(git("show", f"{revision}:timeline.svg"), body)
                    self.assertEqual(git("rev-parse", "origin/main"), git("rev-parse", "HEAD"))
                    if repeat:
                        self.assertEqual(before, git("rev-parse", "HEAD"))
