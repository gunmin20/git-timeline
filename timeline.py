"""Generate an SVG timeline of public GitHub repositories."""
import argparse
import json
import os
import re
from datetime import date, datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import quote
from xml.sax.saxutils import escape

def valid_label(value):
    return (isinstance(value, str) and bool(value.strip())
            and not re.search(r"[^\x09\x0a\x0d\x20-\ud7ff\ue000-\ufffd\U00010000-\U0010ffff]", value))

def api(path, private=False):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "GitTimeline"}
    token = os.getenv("TIMELINE_PRIVATE_TOKEN") if private else os.getenv("GITHUB_TOKEN")
    request = Request("https://api.github.com/" + path, headers=headers)
    if token:
        # Do not forward credentials when urllib follows a redirect.
        request.add_unredirected_header("Authorization", "Bearer " + token)
    try:
        with urlopen(request, timeout=30) as response:
            return json.load(response)
    except (OSError, ValueError) as exc:
        code = getattr(exc, "code", None)
        detail = f" (HTTP {code})" if isinstance(code, int) else ""
        raise RuntimeError(f"GitHub API request failed{detail}. Check access and rate limits.") from None

def day(value):
    return date.fromisoformat(value[:10])

def collect(owner):
    projects = []
    for page in range(1, 101):
        repos = api(f"users/{quote(owner, safe='')}/repos?type=owner&per_page=100&page={page}")
        for repo in repos:
            if repo["private"] or repo["fork"] or repo["size"] == 0:
                continue
            projects.append({"name": repo["name"], "start": day(repo["created_at"]),
                             "end": day(repo.get("pushed_at") or repo["created_at"]), "archived": repo["archived"]})
        if len(repos) < 100:
            return projects
    raise RuntimeError("Repository pagination limit exceeded")

def collect_selected_private(owner, config):
    selected = config.get("private_projects", {})
    if not isinstance(selected, dict):
        raise ValueError("private_projects must be an object")
    if not selected:
        return []
    if not os.getenv("TIMELINE_PRIVATE_TOKEN"):
        raise ValueError("TIMELINE_PRIVATE_TOKEN is required for selected private projects")
    projects = []
    for name, alias in selected.items():
        if name in (".", "..") or not re.fullmatch(r"[A-Za-z0-9_.-]+", name) or not valid_label(alias):
            raise ValueError("Invalid private project name or display alias")
        repo = api(f"repos/{quote(owner, safe='')}/{quote(name, safe='')}", private=True)
        if not repo["private"] or repo["fork"] or repo["size"] == 0:
            continue
        projects.append({"name": name, "private_alias": alias, "private": True,
                         "start": day(repo["created_at"]), "end": day(repo.get("pushed_at") or repo["created_at"]), "archived": repo["archived"]})
    return projects

STATUS_COLORS = {
    "development": "#58a6ff", "inactive": "#d29922",
    "completed": "#3fb950", "archived": "#8b949e",
}
STATUS_LABELS = {"development": "Developing", "inactive": "Inactive",
                 "completed": "Completed", "archived": "Archived"}
RELEASE_COLORS = {"pre-release": "#a371f7", "released": "#3fb950"}
# Preserve explicit v1 overrides without inferring them from release history.
ALL_STATUS_COLORS = {**STATUS_COLORS, "paused": "#d29922", **RELEASE_COLORS}

def activity_status(project, today, inactive_days):
    if project.get("archived"):
        return "archived"
    # At collection time end is the last push, before manual date overrides.
    last_push = project.get("end")
    if last_push and (today - last_push).days > inactive_days:
        return "inactive"
    return "development"

def configure(projects, config, *, today=None):
    if not isinstance(config, dict):
        raise ValueError("Configuration must be an object")
    today = today or datetime.now(timezone.utc).date()
    inactive_days = config.get("inactive_days", 90)
    if type(inactive_days) is not int or inactive_days < 1:
        raise ValueError("inactive_days must be a positive integer")
    include = config.get("include", [])
    exclude = config.get("exclude", [])
    overrides = config.get("projects", {})
    for names in (include, exclude):
        if not isinstance(names, list) or not all(isinstance(n, str) for n in names):
            raise ValueError("include/exclude must be lists of repository names")
    if not isinstance(overrides, dict):
        raise ValueError("projects must be an object")
    include, exclude = set(map(str.lower, include)), set(map(str.lower, exclude))
    overrides = {k.lower(): v for k, v in overrides.items()}
    result = []
    for p in projects:
        key = p["name"].lower()
        if (include and key not in include) or key in exclude:
            continue
        # Let public configurations hide a private row without naming its repository.
        if p.get("private") and str(p.get("private_alias", "")).strip().lower() in exclude:
            continue
        settings = overrides.get(key, {})
        if not isinstance(settings, dict):
            raise ValueError("Project settings must be objects")
        name = p.get("private_alias", settings.get("name", p["name"]))
        status = settings.get("status", activity_status(p, today, inactive_days))
        if not valid_label(name):
            raise ValueError("Project name must be nonempty XML-compatible text")
        if not isinstance(status, str) or status not in ALL_STATUS_COLORS:
            raise ValueError("Invalid project status")
        color = settings.get("color", ALL_STATUS_COLORS[status])
        if not isinstance(color, str) or not re.fullmatch(r"#[0-9a-fA-F]{6}", color):
            raise ValueError("Color must be #RRGGBB")
        date_values = {field: p.get(field) for field in ("start", "end")}
        for field in ("start", "end"):
            if field in settings:
                value = settings[field]
                if not isinstance(value, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
                    raise ValueError(f"Project {field} date must use YYYY-MM-DD")
                try:
                    date_values[field] = date.fromisoformat(value)
                except ValueError as exc:
                    raise ValueError(f"Invalid project {field} date") from exc
        if date_values["start"] is not None and date_values["end"] is not None and date_values["end"] < date_values["start"]:
            raise ValueError("Project end date cannot be earlier than start date")
        configured = dict(p, repository=p["name"], name=name, status=status, color=color,
                          manual_status="status" in settings, manual_color="color" in settings,
                          manual_dates=any(k in settings for k in ("start", "end")))
        for field, value in date_values.items():
            if value is not None:
                configured[field] = value
        result.append(configured)
    return result

def add_releases(owner, projects):
    for p in projects:
        if p.get("private"):
            continue
        releases = []
        repo = quote(p.get("repository", p["name"]), safe="")
        for page in range(1, 101):
            batch = api(f"repos/{quote(owner, safe='')}/{repo}/releases?per_page=100&page={page}")
            for release in batch:
                if not release["draft"] and release.get("published_at"):
                    releases.append({"date": day(release["published_at"]), "tag": release["tag_name"], "prerelease": release["prerelease"]})
            if len(batch) < 100:
                break
        else:
            raise RuntimeError("Release pagination limit exceeded")
        p["releases"] = releases
    return projects

def render(projects, theme="dark"):
    bg, fg, muted, grid = ("#0d1117", "#e6edf3", "#8b949e", "#30363d") if theme == "dark" else ("#ffffff", "#24292f", "#57606a", "#d0d7de")
    projects = sorted(projects, key=lambda p: (p.get("start") or p.get("end") or date.max, p["name"]))
    today = datetime.now(timezone.utc).date()
    dates = [today]
    for p in projects:
        dates.extend(d for d in (p.get("start"), p.get("end")) if d is not None)
        dates.extend(r["date"] for r in p.get("releases", []))
    start, end = min(dates), max(dates)
    span = max(1, (end-start).days)
    def x(d):
        return 220 + 540 * (d-start).days / span
    height = 178 + 38 * max(1, len(projects))
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="800" height="{height}" viewBox="0 0 800 {height}" role="img" aria-label="Project development timeline">',
           f'<rect width="800" height="{height}" rx="12" fill="{bg}" stroke="{grid}"/>',
           f'<g font-family="Arial,sans-serif" fill="{fg}">',
           '<text x="24" y="30" font-size="20" font-weight="bold">Project Development Timeline</text>',
           f'<text x="24" y="51" font-size="11" fill="{muted}">Project dates (UTC) · Defaults to repository creation and last push</text>']
    intervals = min(4, (end-start).days)
    for i in range(intervals + 1):
        d = date.fromordinal(start.toordinal() + round(span*i/max(1, intervals)))
        xx = x(d)
        out.append(f'<line x1="{xx:.1f}" x2="{xx:.1f}" y1="78" y2="{height-76}" stroke="{grid}" stroke-dasharray="3 4"/>')
        anchor = "start" if i == 0 else "end" if i == intervals else "middle"
        label_x = xx + 2 if i == 0 else xx - 2 if i == intervals else xx
        tick_label = d.isoformat() if span > 120 else d.strftime("%b %d")
        out.append(f'<text x="{label_x:.1f}" y="72" text-anchor="{anchor}" font-size="10" fill="{muted}"><title>{d.isoformat()}</title>{tick_label}</text>')
    today_x = x(today)
    out.append(f'<line id="today-marker" x1="{today_x:.1f}" x2="{today_x:.1f}" y1="78" y2="{height-76}" stroke="#d29922" stroke-width="1.5" stroke-dasharray="2 3"/>')
    today_anchor = "start" if today_x > 710 else "end"
    today_label_x = today_x + 5 if today_anchor == "start" else today_x - 5
    out.append(f'<text x="{today_label_x:.1f}" y="88" text-anchor="{today_anchor}" font-size="9" fill="#d29922">Today</text>')
    for i, p in enumerate(projects):
        y = 98 + i*38
        name = p["name"]
        status = p.get("status") or activity_status(p, today, 90)
        color = p.get("color") or ALL_STATUS_COLORS.get(status, muted)
        label = name if len(name) <= 25 else name[:22] + "..."
        # Constrain wide glyphs to the space before the first grid line.
        fit = ' textLength="180" lengthAdjust="spacingAndGlyphs"' if sum(12 if ord(c) > 127 or c in "WM@" else 7 for c in label) > 180 else ""
        out.append(f'<text x="24" y="{y+6}" font-size="12"{fit}><title>{escape(name)}</title>{escape(label)}</text>')
        # The label remains readable when a diamond covers a very short bar.
        status_label = STATUS_LABELS.get(status, status.capitalize())
        out.append(f'<circle cx="27" cy="{y+17}" r="3" fill="{color}"/>'
                   f'<text x="36" y="{y+20}" font-size="10" fill="{muted}">{escape(status_label)}</text>')
        first, last = p.get("start"), p.get("end")
        if first is None and last is None:
            out.append(f'<text x="224" y="{y+12}" font-size="11" fill="{muted}">Dates unavailable</text>')
        else:
            left = x(first or last)
            width = max(5, x(last or first)-left)
            period = f"{first or 'unknown'} to {last or 'unknown'}"
            out.append(f'<rect x="{left:.1f}" y="{y}" width="{width:.1f}" height="16" rx="4" fill="{color}"><title>{period} | {escape(status)}</title></rect>')
        for release in p.get("releases", []):
            xx = x(max(start, release["date"]))
            marker = RELEASE_COLORS["pre-release" if release["prerelease"] else "released"]
            out.append(f'<path d="M {xx:.1f} {y-3} l 5 11 -5 11 -5 -11 Z" fill="{marker}" stroke="{fg}"><title>{escape(release["tag"])} | {release["date"]}</title></path>')
    if not projects:
        out.append('<text x="24" y="106" font-size="13">No matching repositories.</text>')
    out.append(f'<line x1="24" x2="776" y1="{height-64}" y2="{height-64}" stroke="{grid}"/>')
    for row, (heading, entries) in enumerate((
        ("Status", [(STATUS_LABELS[k], c) for k, c in STATUS_COLORS.items()]),
        ("Milestones", [("Pre-release", RELEASE_COLORS["pre-release"]), ("Release", RELEASE_COLORS["released"])]),
    )):
        y = height - 44 + row * 24
        out.append(f'<text x="24" y="{y+4}" font-size="12" font-weight="bold">{heading}</text>')
        for i, (label, color) in enumerate(entries):
            xx = 126 + i * 168
            if row == 0:
                out.append(f'<rect x="{xx-8}" y="{y-4}" width="16" height="8" rx="3" fill="{color}"/>')
            else:
                out.append(f'<polygon points="{xx},{y-6} {xx+5},{y} {xx},{y+6} {xx-5},{y}" fill="{color}"/>')
            out.append(f'<text x="{xx+16}" y="{y+4}" font-size="12" fill="{fg}">{label}</text>')
    return "\n".join(out + ["</g></svg>"]) + "\n"

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("owner")
    parser.add_argument("--include", nargs="+", help="Only include these repository names")
    parser.add_argument("--theme", choices=["dark", "light"])
    parser.add_argument("--output", default="timeline.svg")
    parser.add_argument("--config", type=Path)
    parser.add_argument("--releases", action="store_true", help="Fetch release markers without changing development status")
    args = parser.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9-]+", args.owner):
        parser.error("Invalid GitHub username")
    try:
        config = json.loads(args.config.read_text(encoding="utf-8")) if args.config else {}
        if not isinstance(config, dict):
            raise ValueError("Configuration must be an object")
        private_config = os.getenv("TIMELINE_PRIVATE_PROJECTS")
        if private_config:
            config["private_projects"] = json.loads(private_config)
        projects = collect(args.owner) + collect_selected_private(args.owner, config)
        if args.include:
            projects = [p for p in projects if p["name"].lower() in {n.lower() for n in args.include}]
        projects = configure(projects, config)
        theme = args.theme or config.get("theme", "dark")
        if theme not in ("dark", "light"):
            raise ValueError("Invalid theme")
        if args.releases:
            projects = add_releases(args.owner, projects)
    except (ValueError, OSError, RuntimeError) as exc:
        parser.error(str(exc))
    svg = render(projects, theme)
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(svg, encoding="utf-8")

if __name__ == "__main__":
    main()
