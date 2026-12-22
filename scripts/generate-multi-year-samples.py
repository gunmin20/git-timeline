"""Generate the documentation's fictional multi-year SVGs without network access."""
from datetime import date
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


def main():
    projects = sample_projects()
    bounds = timeline_bounds(projects, {"period": "multi-year", "start_year": 2023,
                                       "end_year": 2025}, date(2025, 12, 31))
    for theme in ("dark", "light"):
        path = ROOT / "docs" / "assets" / f"timeline-multi-year-{theme}.svg"
        path.write_text(render(projects, theme=theme, bounds=bounds), encoding="utf-8")


if __name__ == "__main__":
    main()
