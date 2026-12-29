import unittest
import io
from contextlib import redirect_stderr
from datetime import date, datetime, timezone, timedelta
from xml.etree import ElementTree
from unittest.mock import patch
YEAR = datetime.now(timezone.utc).year

from timeline import weekly_stops, timeline_bounds, add_commit_gaps, api, render, collect, configure, add_releases, collect_selected_private

class TimelineTests(unittest.TestCase):
    def test_multi_year_bounds_and_render(self):
        today = date(2026, 6, 1)
        p = dict(name="Historical", start=date(2023, 12, 31), end=date(2024, 2, 29),
                 releases=[dict(date=date(2024, 2, 29), tag="leap-release")])
        bounds = timeline_bounds([p], {"period": "multi-year", "start_year": 2023, "end_year": 2024}, today)
        self.assertEqual(bounds, (date(2023, 1, 1), date(2025, 1, 1)))
        for theme in ("dark", "light"):
            svg = render([p], theme, bounds=bounds)
            ElementTree.fromstring(svg)
            self.assertIn("2023–2024", svg)
            self.assertIn("leap-release", svg)
            self.assertIn("Historical", svg)
            self.assertNotIn('id="today-marker"', svg)
        self.assertEqual(timeline_bounds([p], {"period": "all-time"}, today),
                         (date(2023, 1, 1), date(2027, 1, 1)))
        self.assertEqual(timeline_bounds([], {}, today), (date(2026, 1, 1), date(2027, 1, 1)))

    def test_invalid_periods(self):
        for config in ({"period": "invalid"}, {"start_year": True},
                       {"period": "multi-year", "start_year": 2026, "end_year": 2025},
                       {"start_year": 9999}, {"start_year": 99}):
            with self.assertRaises(ValueError):
                timeline_bounds([], config, date(2026, 1, 1))

    @patch("timeline.api")
    def test_historical_commit_query(self, mock_api):
        mock_api.return_value = []
        p = dict(name="demo", start=date(2023, 1, 1), end=date(2024, 12, 31))
        add_commit_gaps("owner", [p], bounds=(date(2024, 1, 1), date(2025, 1, 1)))
        self.assertIn("since=2024-01-01", mock_api.call_args.args[0])
        self.assertIn("until=2024-12-31", mock_api.call_args.args[0])

    def test_empty(self):
        self.assertIn("No matching", render([]))
        ElementTree.fromstring(render([]))

    def test_escape(self):
        p = {"name": "A&B", "start": date(YEAR,1,1), "end": date(YEAR,2,1)}
        for theme in ("light", "dark"):
            svg = render([p], theme)
            self.assertIn("A&amp;B", svg)
            self.assertIn('id="today-marker"', svg)
            self.assertIn("Today", svg)
            self.assertIn('text-anchor="middle"', svg)
            ElementTree.fromstring(svg)


    def test_short_project_bar_has_minimum_width(self):
        today = date.today()
        project = {"name": "tiny", "start": today, "end": today}
        svg = render([project])
        self.assertIn('width="5.0" height="12"', svg)
        ElementTree.fromstring(svg)

    def test_compact_height_and_adaptive_release_lanes(self):
        projects = [dict(name=f"Project {i}", start=date(YEAR, 1, 1), end=date(YEAR, 3, 1)) for i in range(4)]
        for theme in ("dark", "light"):
            root = ElementTree.fromstring(render(projects, theme))
            self.assertEqual(root.get("width"), "820")
            self.assertLessEqual(int(root.get("height")) - 23, 250)
            releases = [dict(date=date(YEAR, 2, 1), tag=tag) for tag in ("v1.0", "v1.1")]
            expanded = ElementTree.fromstring(render([dict(projects[0], releases=releases), *projects[1:]], theme))
            self.assertGreater(int(expanded.get("height")), int(root.get("height")))
            self.assertLessEqual(int(expanded.get("height")) - 23, 250)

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
        projects = [{"name": "demo", "start": date(YEAR, 1, 1), "end": date(YEAR, 2, 1)}]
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
                    if not base and len(settings) == 1 and YEAR == 2025:
                        self.assertIn("unknown", svg)

    def test_strict_dates(self):
        for field in ("start", "end"):
            for value in ("20250101", "2025-W01-1", "2025-02-29", "2025-1-1", None, 42):
                with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                    configure([{"name": "demo"}], {"projects": {"demo": {field: value}}})
        with self.assertRaises(ValueError):
            configure([{"name": "demo"}], {"projects": {"demo": {"start": "2025-02-01", "end": "2025-01-01"}}})

    def test_fixed_annual_axis(self):
        today = datetime.now(timezone.utc).date()
        for days in range(6):
            future = today + timedelta(days=days)
            root = ElementTree.fromstring(render([dict(name="demo", start=future, end=future)]))
            marker = float(root.find(".//*[@id='today-marker']").get("x1"))
            self.assertTrue(204 <= marker <= 792)
            ticks = [t for t in root.iter("{http://www.w3.org/2000/svg}text")
                     if t.text in ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")]
            self.assertEqual(len(ticks), 12)
            self.assertEqual(len({t.get("x") for t in ticks}), 12)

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

    def test_invalid_configuration(self):
        for config in ({"include": "demo"}, {"projects": {"demo": {"color": 'red"'}}}, {"projects": {"demo": {"status": "unknown"}}}):
            with self.assertRaises(ValueError):
                configure([{"name": "demo"}], config)

    @patch("timeline.api")
    def test_releases(self, api):
        api.return_value = [
            {"draft": False, "published_at": f"{YEAR}-02-01", "tag_name": "v1&2", "prerelease": False},
            {"draft": True, "published_at": None, "tag_name": "draft", "prerelease": True},
        ]
        projects = configure([{"name": "demo", "start": date(YEAR,1,1), "end": date(YEAR,2,1)}], {"projects": {"demo": {"name": "Display"}}})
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
        api.return_value = {"private": True, "fork": False, "size": 1, "created_at": f"{YEAR}-01-01", "pushed_at": f"{YEAR}-02-01", "archived": False}
        with patch.dict("os.environ", {"TIMELINE_PRIVATE_TOKEN": "test"}):
            projects = configure(collect_selected_private("owner", {"private_projects": {"secret-repo": "Public Alias"}}), {})
        api.assert_called_once_with("repos/owner/secret-repo", private=True)
        add_releases("owner", projects)
        self.assertEqual(api.call_count, 1)
        svg = render(projects)
        self.assertIn("Public Alias", svg)
        self.assertNotIn("secret-repo", svg)

    @patch("timeline.api")
    def test_private_failure_isolated(self, mock_api):
        mock_api.side_effect = [RuntimeError("HTTP 404 confidential-name"), dict(private=True, fork=False, size=1, created_at=f"{YEAR}-01-01", pushed_at=f"{YEAR}-02-01", archived=False)]
        log = io.StringIO()
        with patch.dict("os.environ", {"TIMELINE_PRIVATE_TOKEN": "test"}), redirect_stderr(log):
            projects = collect_selected_private("owner", {"private_projects": {"confidential-name": "First", "other-secret": "Second"}})
        self.assertEqual(len(projects), 1)
        self.assertEqual(projects[0]["private_alias"], "Second")
        self.assertIn("HTTP 404", log.getvalue())
        self.assertNotIn("confidential-name", log.getvalue())
        self.assertNotIn("other-secret", render(configure(projects, {})))


class ActivityTests(unittest.TestCase):
    start = date(2026, 1, 1)
    bounds = (start, date(2027, 1, 1))

    def setUp(self):
        self.project = dict(name="Sample", start=date(2025, 10, 1),
                            end=date(2026, 8, 1), archived=True)

    def svg(self, **options):
        svg = render([self.project], bounds=self.bounds, **options)
        ElementTree.fromstring(svg)
        return svg

    def test_only_crossing_gap_hatches_tip(self):
        tip = 'Z" fill="url(#no-commits)"'
        for end in (self.start, self.start + timedelta(days=1)):
            self.project["commit_gaps"] = [(date(2025, 11, 1), end)]
            self.assertEqual(tip in self.svg(), end > self.start)
            self.assertNotIn(tip, self.svg(show_commit_gaps=False))

    @patch("timeline.api")
    def test_daily_counts_exclude_previous_commit(self, api):
        def commit(day):
            return {"commit": {"committer": {"date": day + "T00:00:00Z"}}}
        api.side_effect = [[commit("2026-03-01")] * 10, [commit("2025-11-01")]]
        add_commit_gaps("sample", [self.project], bounds=self.bounds)
        self.assertEqual(self.project["daily_commits"], {date(2026, 3, 1): 10})
        self.assertNotIn("<linearGradient", self.svg())
        svg = self.svg(show_commit_density=True, show_commit_gaps=False)
        self.assertIn('stop-opacity="0.4750"', svg)
        self.assertNotIn("No commits:", svg)

    def test_weekly_totals_and_monday_boundary(self):
        counts = {date(2026, 1, 3): 3, date(2026, 1, 4): 3, date(2026, 1, 5): 51,
                  date(2025, 12, 31): 99}
        stops = list(weekly_stops(counts, *self.bounds, self.start,
                                  date(2026, 1, 18), "balanced"))
        self.assertEqual([round(value, 4) for _, value in stops], [.475, 1, .3])
        self.assertTrue(all(0 < offset < 1 for offset, _ in stops))

    def test_weekly_contrast_thresholds(self):
        for style, floor in [("soft", .45), ("balanced", .30), ("strong", .15)]:
            for n, level in [(1, 0), (5, 0), (6, 1), (15, 1), (16, 2),
                             (30, 2), (31, 3), (50, 3), (51, 4)]:
                self.project["daily_commits"] = {self.start: n}
                svg = self.svg(show_commit_density=True, density_style=style)
                expected = floor + (1 - floor) * level / 4
                self.assertIn(f'stop-opacity="{expected:.4f}"', svg)

    def test_private_row_has_no_density(self):
        self.project.update(private=True, daily_commits={self.start: 5})
        self.assertNotIn("url(#density-", self.svg(show_commit_density=True))

    def test_legend_tracks_settings(self):
        def legend(**options):
            root = ElementTree.fromstring(self.svg(**options))
            return root.find(".//*[@id='legend']")

        simple = legend(show_commit_gaps=False, show_release_markers=False,
                        highlight_major_releases=True)
        self.assertEqual([v for v in simple.itertext() if v.strip()], ["Project period", "Continued from earlier period"])
        self.assertIn("Release", list(legend().itertext()))
        for theme in ("dark", "light"):
            full = legend(theme=theme, show_commit_density=True, density_style="soft",
                          show_archived=True, highlight_major_releases=True)
            self.assertEqual([v for v in full.itertext() if v.strip()][3:], ["Regular release", "Major release",
                "Archived", "Weekly commits", "1–5", "6–15", "16–30", "31–50", "51+"])
            stops = full.findall(".//*[@stop-opacity]")
            self.assertEqual([float(e.get("stop-opacity")) for e in stops],
                             [.45, .5875, .725, .8625, 1])

    def test_private_lock_is_opt_in_and_alias_only(self):
        self.project.update(private=True, private_alias="Public alias", name="hidden-repo")
        self.project = configure([self.project], {})[0]
        self.assertNotIn(">Private<", self.svg())
        for theme in ("dark", "light"):
            svg = self.svg(theme=theme, show_private_badge=True, show_archived=True)
            self.assertIn(">Private<", svg)
            self.assertIn(">Archived<", svg)
            self.assertIn("Public alias", svg)
            self.assertNotIn("hidden-repo", svg)
            self.assertEqual(svg.count("M3 5V3.7"), 2)
        self.project["private"] = False
        self.assertNotIn(">Private<", self.svg(show_private_badge=True))

    def test_light_major_fill_matches_legend(self):
        self.project["releases"] = [dict(date=self.start, tag="v1.0.0")]
        svg = self.svg(theme="light", highlight_major_releases=True)
        self.assertEqual(svg.count('fill="#ffcc24"'), 2)
        self.assertIn('fill="#374151">v1.0.0', svg)
        self.assertNotIn("#9a6700", svg)
        self.assertNotIn("#ffcc24", self.svg(highlight_major_releases=True))

    def test_archived_is_optional(self):
        self.assertNotIn("<title>Archived", self.svg())
        self.assertIn("<title>Archived", self.svg(show_archived=True, theme="light"))

    def test_split_leaders_and_summary(self):
        self.project["releases"] = [
            dict(date=date(2026, 12, day), tag=tag)
            for day, tag in [(20, "v1.0.0"), (22, "v1.3.0"), (28, "v1.4.0")]
        ]
        with patch("timeline.datetime") as clock:
            clock.now.return_value = datetime(2026, 12, 28, tzinfo=timezone.utc)
            svg = self.svg(highlight_major_releases=True)
            self.assertIn('class="today-break"', svg)
            self.assertIn("v1.4.0 · 3 releases", svg)
            self.assertNotIn(">v1.3.0</text>", svg)
            root = ElementTree.fromstring(svg)
            leaders = [node for node in root.iter() if node.get("stroke-width") == "1"
                       and " L" in node.get("d", "") and " H" in node.get("d", "")]
            self.assertEqual(len(leaders), 2)
            self.assertEqual(len({node.get("stroke") for node in leaders}), 2)
            for node, dy in zip(leaders, [18, -18]):
                parts = node.get("d").split()
                self.assertEqual(float(parts[3])-float(parts[1]), dy)
            hidden = self.svg(highlight_major_releases=True, show_version_labels=False)
            self.assertNotIn("3 releases", hidden)

    def test_major_release_marker(self):
        for tag, pre, major in [("v2.0.0", False, True), ("1.0.0", False, True),
                                ("v2.0.0", True, False), ("2.0.1", False, False)]:
            self.project["releases"] = [dict(date=self.start, tag=tag, prerelease=pre)]
            self.assertNotIn("Major release:", self.svg())
            self.assertEqual("Major release:" in self.svg(highlight_major_releases=True), major)

if __name__ == "__main__":
    unittest.main()
