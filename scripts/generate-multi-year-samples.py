"""Generate the documentation's fictional annual and multi-year SVGs without network access."""
from datetime import date, timedelta
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from timeline import render, timeline_bounds


def sample_projects():
    d = date.fromisoformat
    return [
        {"name": "Project 1", "start": d("2022-08-01"), "end": d("2024-05-01"),
         "releases": [{"date": d("2023-05-10"), "tag": "v1.0.0"},
                      {"date": d("2024-04-10"), "tag": "v1.2.0"}]},
        {"name": "Project 2", "start": d("2023-09-01"), "end": d("2025-06-20"),
         "commit_gaps": [(d("2024-03-01"), d("2024-07-01"))],
         "releases": [{"date": d("2024-10-01"), "tag": "v1.0.0"},
                      {"date": d("2025-06-20"), "tag": "v1.1.0"}]},
        {"name": "Project 3", "start": d("2024-09-15"), "end": d("2025-11-20"),
         "releases": [{"date": d("2025-02-15"), "tag": "v0.1.0"},
                      {"date": d("2025-11-20"), "tag": "v1.0.0"}]},
    ]


def annual_projects():
    d = date.fromisoformat
    return [
        {"name": "Orbit Engine", "start": d("2024-08-01"), "end": d("2025-12-23"),
         "releases": [{"date": d("2025-02-12"), "tag": "v1.0.0"},
                      {"date": d("2025-07-16"), "tag": "v1.3.0"},
                      {"date": d("2025-12-12"), "tag": "v2.0.0"},
                      {"date": d("2025-12-22"), "tag": "v2.0.1"}]},
        {"name": "Studio Prototype", "private": True, "start": d("2025-02-11"),
         "end": d("2025-11-25")},
        {"name": "Pixel Atlas", "start": d("2025-03-07"), "end": d("2025-11-15"),
         "commit_gaps": [(d("2025-05-25"), d("2025-08-10"))],
         "releases": [{"date": d("2025-09-05"), "tag": "v1.0.0"}]},
        {"name": "Frame Tools", "archived": True, "start": d("2025-05-01"),
         "end": d("2025-08-02")},
    ]


def add_activity(projects):
    for index, project in enumerate(projects):
        if project.get("private"):
            continue
        counts = {}
        day = project["start"]
        week = 0
        while day <= project["end"]:
            if not any(a < day < b for a, b in project.get("commit_gaps", [])):
                counts[day] = (3, 12, 24, 43, 61, 35, 17, 8)[(week // 3 + index) % 8]
            day += timedelta(days=7)
            week += 1
        project["daily_commits"] = counts


def main():
    projects = sample_projects()
    bounds = timeline_bounds(projects, {"period": "multi-year", "start_year": 2023,
                                       "end_year": 2025}, date(2025, 12, 31))
    projects[0]["archived"] = True
    assets = ROOT / "docs" / "assets"
    assets.mkdir(parents=True, exist_ok=True)
    for prefix, rows, period in [
        ("timeline", annual_projects(), (date(2025, 1, 1), date(2026, 1, 1))),
        ("timeline-multi-year", projects, bounds),
    ]:
        add_activity(rows)
        for theme in ("dark", "light"):
            svg = render(rows, theme=theme, bounds=period, show_commit_density=True,
                         show_archived=True, show_private_badge=True, highlight_major_releases=True)
            (assets / f"{prefix}-{theme}.svg").write_text(svg, encoding="utf-8")


if __name__ == "__main__":
    main()
