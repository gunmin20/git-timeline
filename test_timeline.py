import unittest
from datetime import date, datetime, timezone, timedelta
from xml.etree import ElementTree
from unittest.mock import patch
from timeline import api, render, collect, configure, add_releases, collect_selected_private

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

    def test_date_combinations(self):
        for base in ({}, {"start": date(2025, 1, 1), "end": date(2025, 4, 1)}):
            for settings in ({}, {"start": "2025-02-01"}, {"end": "2025-03-01"},
                             {"start": "2025-02-01", "end": "2025-03-01"}):
                with self.subTest(base=base, settings=settings):
                    projects = configure([dict(base, name="demo")], {"projects": {"demo": settings}})
                    self.assertEqual(projects[0]["manual_dates"], bool(settings))
                    for key in ("start", "end"):
                        expected = date.fromisoformat(settings[key]) if key in settings else base.get(key)
                        self.assertEqual(projects[0].get(key), expected)
                    svg = render(projects)
                    ElementTree.fromstring(svg)
                    self.assertEqual("Dates unavailable" in svg, not base and not settings)
                    if not base and len(settings) == 1:
                        self.assertIn("unknown", svg)

    def test_strict_dates(self):
        for field in ("start", "end"):
            for value in ("20250101", "2025-W01-1", "2025-02-29", "2025-1-1", None, 42):
                with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                    configure([{"name": "demo"}], {"projects": {"demo": {field: value}}})
        with self.assertRaises(ValueError):
            configure([{"name": "demo"}], {"projects": {"demo": {"start": "2025-02-01", "end": "2025-01-01"}}})

    def test_short_and_future_axis(self):
        today = datetime.now(timezone.utc).date()
        for days in range(6):
            future = today + timedelta(days=days)
            root = ElementTree.fromstring(render([dict(name="demo", start=future, end=future)]))
            self.assertEqual(float(root.find(".//*[@id='today-marker']").get("x1")), 220)
            ticks = root.findall(".//*[@y='72']")
            self.assertEqual(len({t.get("x") for t in ticks}), min(5, days + 1))
            self.assertEqual(len(ticks), min(5, days + 1))

    @patch("timeline.urlopen")
    def test_credentials_and_errors(self, open_url):
        open_url.side_effect = OSError("sensitive detail")
        with patch.dict("os.environ", {"GITHUB_TOKEN": "public", "TIMELINE_PRIVATE_TOKEN": "private"}):
            for private, expected in ((False, "public"), (True, "private")):
                with self.assertRaises(RuntimeError) as error:
                    api("repos/demo/fixture", private)
                self.assertNotIn("sensitive detail", str(error.exception))
                request = open_url.call_args.args[0]
                self.assertEqual(request.get_header("Authorization"), "Bearer " + expected)
                self.assertNotIn("Authorization", request.headers)

    @patch("timeline.api")
    def test_missing_push_timestamp(self, mock_api):
        repo = dict(name="demo", private=False, fork=False, size=1, archived=False,
                    created_at="2025-01-01", pushed_at=None)
        mock_api.return_value = [repo]
        self.assertEqual(collect("owner")[0]["end"], date(2025, 1, 1))

    def test_invalid_xml_label(self):
        with self.assertRaises(ValueError):
            configure([{"name": "demo"}], {"projects": {"demo": {"name": "bad\x00label"}}})

    def test_exclude_by_private_alias(self):
        projects = [
            dict(name="visible"),
            dict(name="omit"),
            dict(name="internal-a", private=True, private_alias="Hidden Project"),
            dict(name="internal-b", private=True, private_alias="Other Project"),
        ]
        rows = configure(projects, {"exclude": ["OMIT", "hidden project"]})
        self.assertEqual([p["name"] for p in rows], ["visible", "Other Project"])

    def test_legacy_status_colors(self):
        for status, color in {"paused": "#d29922", "released": "#3fb950",
                              "pre-release": "#a371f7", "development": "#58a6ff",
                              "archived": "#8b949e"}.items():
            with self.subTest(status=status):
                settings = {"projects": {"demo": {"status": status}}}
                row = configure([{"name": "demo", "end": date(2020, 1, 1)}], settings)[0]
                self.assertEqual((row["status"], row["color"]), (status, color))
                self.assertNotIn("<path ", render([row]))

    def test_activity_threshold(self):
        today = date(2026, 12, 20)
        def status(age, config=None, **kw):
            row = dict(name="demo", end=today-timedelta(days=age), **kw)
            return configure([row], config or {}, today=today)[0]["status"]
        self.assertEqual(status(90), "development")
        self.assertEqual(status(91), "inactive")
        self.assertEqual(status(31, {"inactive_days": 30}), "inactive")
        self.assertEqual(status(91, archived=True), "archived")
        self.assertEqual(status(91, {"projects": {"demo": {"status": "completed"}}}, archived=True), "completed")
        self.assertEqual(status(1, {"projects": {"demo": {"end": "2025-01-01"}}}), "development")
        self.assertEqual(status(91, {"projects": {"demo": {"end": today.isoformat()}}}), "inactive")
        self.assertEqual(status(1, {"projects": {"demo": {"status": "inactive"}}}), "inactive")
        self.assertEqual(status(1, {"projects": {"demo": {"status": "completed"}}}), "completed")
        for invalid in (0, -1, True, 1.5, None, "30"):
            with self.assertRaises(ValueError):
                configure([], {"inactive_days": invalid})

    @patch("timeline.api")
    def test_markers_never_change_bars(self, api):
        api.return_value = [dict(draft=False, published_at="2026-12-20", tag_name=tag, prerelease=pre)
                            for tag, pre in [("v1", False), ("v2-beta", True)]]
        for status in ("development", "inactive", "completed", "archived", "paused", "released", "pre-release"):
            settings = {"status": status, "color": "#123abc"}
            rows = configure([dict(name="demo", start=date(2026,1,1), end=date(2026,12,19))],
                             {"projects": {"demo": settings}})
            self.assertNotIn("<path ", render(rows))
            add_releases("owner", rows)
            self.assertEqual(rows[0]["status"], status)
            root = ElementTree.fromstring(render(rows))
            self.assertEqual(root.find(".//*[@height='16']").get("fill"), "#123abc")
            self.assertEqual([e.get("fill") for e in root.findall(".//{*}path")], ["#3fb950", "#a371f7"])
            self.assertEqual(len(root.findall(".//{*}polygon")), 2)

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
        before = dict(projects[0])
        add_releases("owner", projects)
        self.assertIn("/demo/releases", api.call_args.args[0])
        self.assertEqual({k: projects[0][k] for k in before}, before)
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
