"""Generate an SVG timeline of public GitHub repositories."""
import argparse
from difflib import get_close_matches
from collections import Counter
import json
import os
import re
import sys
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

def private_selection(config):
    selected = config.get("private_projects", {})
    if not isinstance(selected, dict):
        raise ValueError("private_projects must be an object")
    seen = set()
    for name, alias in selected.items():
        if name in (".", "..") or not re.fullmatch(r"[A-Za-z0-9_.-]+", name) or not valid_label(alias):
            raise ValueError("Invalid private project name or display alias")
        if name.lower() in seen:
            raise ValueError("Duplicate private repository selection")
        seen.add(name.lower())
    return selected


def collect_selected_private(owner, config):
    selected = private_selection(config)
    if selected and not os.getenv("TIMELINE_PRIVATE_TOKEN"):
        raise ValueError("TIMELINE_PRIVATE_TOKEN is required for selected private projects")
    projects = []
    for index, (name, alias) in enumerate(selected.items(), 1):
        try:
            repo = api(f"repos/{quote(owner, safe='')}/{quote(name, safe='')}", private=True)
        except RuntimeError as exc:
            code = re.search(r"HTTP (\d{3})", str(exc))
            status = code.group(1) if code else "unknown"
            print(f"Warning: private project #{index} skipped (HTTP {status}). Check token access and repository name.", file=sys.stderr)
            continue
        if not repo["private"] or repo["fork"] or repo["size"] == 0:
            continue
        projects.append({"name": name, "private_alias": alias, "private": True,
                         "start": day(repo["created_at"]), "end": day(repo.get("pushed_at") or repo["created_at"]), "archived": repo["archived"]})
    return projects

def project_settings(p, settings):
    """Check overrides both offline and against actual repository dates."""
    if not isinstance(settings, dict):
        raise ValueError("Project settings must be objects")
    name = p.get("private_alias", settings.get("name", p["name"]))
    status = settings.get("status", "archived" if p.get("archived") else "development")
    if not valid_label(name):
        raise ValueError("Project name must be nonempty XML-compatible text")
    if not isinstance(status, str) or status not in STATUS_COLORS:
        raise ValueError("Invalid project status")
    color = settings.get("color", STATUS_COLORS[status])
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
    return name, status, color, date_values


STATUS_COLORS = {"development": "#58a6ff", "pre-release": "#a371f7", "released": "#3fb950", "paused": "#d29922", "archived": "#8b949e"}

def private_alias(project):
    if project.get("private"):
        return project.get("private_alias", "").strip().lower()
    return ""


def configure(projects, config, *, cli_include=None):
    if not isinstance(config, dict):
        raise ValueError("Configuration must be an object")
    include = config.get("include", [])
    exclude = config.get("exclude", [])
    overrides = config.get("projects", {})
    for names in (include, exclude):
        if not isinstance(names, list) or not all(valid_label(n) for n in names):
            raise ValueError("include/exclude must be lists of nonempty names")
    if not isinstance(overrides, dict):
        raise ValueError("projects must be an object")
    exclude = {name.strip().lower() for name in exclude}
    filters = [{name.strip().lower() for name in names}
               for names in (include, cli_include) if names]
    # Resolve both filters against the original selection. A narrower filter
    # must not turn a conflicting alias into a match for a different project.
    projects = list(projects)
    names = {p["name"].lower() for p in projects}
    aliases = Counter(private_alias(p) for p in projects if p.get("private"))
    for alias, count in aliases.items():
        if alias and (count > 1 or alias in names) and any(alias in f for f in filters):
            print("Warning: ambiguous private alias ignored. Use unique aliases "
                  "that differ from repository names.", file=sys.stderr)
    overrides = {k.lower(): v for k, v in overrides.items()}
    result = []
    for p in projects:
        key = p["name"].lower()
        alias = private_alias(p)
        if key in exclude or (alias and alias in exclude):
            continue
        identifiers = {key}
        if alias and aliases[alias] == 1 and alias not in names:
            identifiers.add(alias)
        if any(identifiers.isdisjoint(selection) for selection in filters):
            continue
        settings = overrides.get(key, {})
        name, status, color, date_values = project_settings(p, settings)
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
                    releases.append({"date": day(release["published_at"]), "published_at": release["published_at"], "tag": release["tag_name"], "prerelease": release["prerelease"]})
            if len(batch) < 100:
                break
        else:
            raise RuntimeError("Release pagination limit exceeded")
        p["releases"] = releases
        if releases and not p.get("manual_status") and not p.get("archived"):
            latest = max(releases, key=lambda r: (r["date"], r.get("published_at", ""), r["tag"]))
            p["status"] = "pre-release" if latest["prerelease"] else "released"
            if not p.get("manual_color"):
                p["color"] = STATUS_COLORS[p["status"]]
    return projects

def find_commit_gaps(commit_dates, threshold=30):
    """Return gaps bounded by two observed commit dates."""
    days = sorted(set(commit_dates))
    return [(a, b) for a, b in zip(days, days[1:]) if (b-a).days >= threshold]


def add_commit_gaps(owner, projects, threshold=30, bounds=None):
    """Inspect default-branch history, including the last commit before this year."""
    today = datetime.now(timezone.utc).date()
    start, end = bounds or (date(today.year, 1, 1), date(today.year+1, 1, 1))
    for p in projects:
        if p.get("private"):
            # Preserve the existing private-project metadata-only policy.
            continue
        if (p.get("end") or start) < start or (p.get("start") or start) >= end:
            continue
        repo = quote(p.get("repository", p["name"]), safe="")
        path = f"repos/{quote(owner, safe='')}/{repo}/commits"
        dates = []
        for page in range(1, 101):
            batch = api(f"{path}?since={start.isoformat()}T00:00:00Z&until={(end-date.resolution).isoformat()}T23:59:59Z&per_page=100&page={page}")
            dates.extend(day(c["commit"]["committer"]["date"]) for c in batch)
            if len(batch) < 100:
                break
        else:
            raise RuntimeError("Commit pagination limit exceeded")
        p["daily_commits"] = Counter(dates)
        if dates and (p.get("start") or start) < start:
            previous = api(f"{path}?until={date.fromordinal(start.toordinal()-1).isoformat()}T23:59:59Z&per_page=1")
            dates.extend(day(c["commit"]["committer"]["date"]) for c in previous)
        p["commit_gaps"] = find_commit_gaps(dates, threshold)
    return projects


def wrap_project_name(name):
    def width(value):
        return sum(12 if ord(c)>127 else 3 if c in " ilI.,:;!|' " else 10 if c in "MW@%" else 7 if c.isupper() else 6 for c in value)
    name = name.strip()
    limit = 170
    if width(name) <= limit:
        return [name]
    splits = [i for i in range(1, len(name)) if name[i].isspace()]
    valid = [i for i in splits if width(name[:i].rstrip()) <= limit and width(name[i:].lstrip()) <= limit]
    if valid:
        i = min(valid, key=lambda i: abs(width(name[:i])-width(name[i:])))
        return [name[:i].rstrip(), name[i:].lstrip()]
    n = max(i for i in range(len(name)+1) if width(name[:i]) <= limit)
    if width(name[n:].lstrip()) <= limit:
        return [name[:n].rstrip(), name[n:].lstrip()]
    spaces = [i for i in splits if i <= n and width(name[:i]) >= limit*0.7]
    if spaces:
        n = spaces[-1]
    rest = name[n:].lstrip()
    k = max(i for i in range(len(rest)+1) if width(rest[:i]+"...") <= limit)
    return [name[:n].rstrip(), rest[:k].rstrip()+"..."]


def timeline_bounds(projects, config, today):
    mode = config.get("period", "annual")
    if mode == "all-time":
        years = [d.year for p in projects for d in (p.get("start"), p.get("end")) if d]
        first, last = min(years + [today.year]), max(years + [today.year])
    elif mode in ("annual", "multi-year"):
        first = config.get("start_year", today.year)
        last = first if mode == "annual" else config.get("end_year", today.year)
    else:
        raise ValueError("Invalid period")
    if type(first) is not int or type(last) is not int or not 100 <= first <= last <= 9998:
        raise ValueError("Invalid timeline year range")
    return date(first, 1, 1), date(last+1, 1, 1)


DENSITY_MIN = {"soft": .45, "balanced": .30, "strong": .15}


def weekly_stops(counts, start, end, first, last, mode):
    """Place each UTC Monday–Sunday total at the midpoint of its visible days."""
    weeks = Counter()
    for day_, count in counts.items():
        if start <= day_ < end and first <= day_ <= last:
            weeks[day_.toordinal() - day_.weekday()] += count
    floor = DENSITY_MIN[mode]
    # A zero week beside an active week brings the gradient back to baseline.
    anchors = {m + delta for m in weeks for delta in (-7, 0, 7)}
    for monday in sorted(anchors):
        lo = max(monday, start.toordinal(), first.toordinal())
        hi = min(monday + 7, end.toordinal(), last.toordinal() + 1)
        if hi <= lo:
            continue
        level = sum(weeks[monday] > n for n in (5, 15, 30, 50))
        offset = ((lo + hi) / 2 - start.toordinal()) / (end - start).days
        yield offset, floor + (1 - floor) * level / 4


def is_major(r):
    return not r.get("prerelease") and re.fullmatch(r"[vV]?[1-9][0-9]*[.]0[.]0", r["tag"])


def annual_carryover(projects, config, start, cli_include):
    """Return repository IDs to retain after filtering, without extending their dates."""
    if ("keep_past_projects" in config or "start_year" in config
            or config.get("period", "annual") != "annual"):
        return set()
    # configure() has already applied both allowlists and all exclusions.
    selected = bool(config.get("include") or cli_include)
    overrides = {key.lower() for key in config.get("projects", {})}
    retained = set()
    for project in projects:
        key = project["repository"]
        last = project.get("end") or project.get("start")
        if last and last < start and (
            selected or project.get("private") or key.lower() in overrides
            or last.year == start.year - 1
        ):
            retained.add(key)
    return retained


def render(projects, theme="dark", show_version_labels=True, bounds=None, *,
           show_commit_density=False, show_archived=False, show_private_badge=False, highlight_major_releases=False,
           show_commit_gaps=True, density_style="balanced", show_release_markers=True,
           keep_past_projects=False, retained_repositories=frozenset()):
    bg, fg, muted, grid, blue, gold = ("#0d1117", "#e6edf3", "#9198a1", "#30363d", "#58a6ff", "#e3b341") if theme == "dark" else ("#ffffff", "#1f2328", "#59636e", "#d1d9e0", "#0969da", "#b58a00")
    major_fill = gold if theme == "dark" else "#ffcc24"
    gold_text = gold if theme == "dark" else "#374151"

    def lock_icon(x0, y0):
        return (f'<g transform="translate({x0} {y0})" fill="none" stroke="{muted}" stroke-width="1.2" stroke-linecap="round">'
                '<rect x="1" y="5" width="10" height="7" rx="1.5"/><path d="M3 5V3.7a3 3 0 0 1 6 0V5 M6 8v1.5"/></g>')

    today = datetime.now(timezone.utc).date()
    start, end = bounds or timeline_bounds(projects, {}, today)
    annual = end.year == start.year + 1
    show_today = start <= today < end
    period_label = f"{start.year} · Annual project activity" if annual else f"{start.year}–{end.year-1} · Project activity"
    span = (end - start).days
    def x(d):
        return 204 + 588 * (min(end, max(start, d)) - start).days / span
    tx = x(today)
    def text_width(label):
        return sum(12 if ord(c) > 127 else 7 for c in label)
    def visible(project):
        first = project.get("start") or project.get("end") or start
        last = project.get("end") or first
        return first < end and (last >= start or keep_past_projects
                                or project.get("repository") in retained_repositories)

    projects = sorted(filter(visible, projects), key=lambda p: (p.get("start") or start, p["name"]))
    rows = []
    cursor = 76
    for p in projects:
        groups = {}
        for release in (p.get("releases", []) if show_release_markers else []):
            if start <= release["date"] < end:
                groups.setdefault(release["date"], []).append(release)
        # Bound each cluster by the newest marker, not the previous member.
        clustered = {}
        anchor = None
        for when in sorted(groups, reverse=True):
            if anchor is None or x(anchor) - x(when) >= 12:
                anchor = when
                clustered[anchor] = []
            clustered[anchor].extend(groups[when])
        groups = clustered
        lanes = [[], []]
        labels = []
        summary = ""
        latest = next(iter(groups), None)
        for when, releases in groups.items():
            if not show_version_labels:
                break
            xx = x(when)
            ordered = sorted(releases, key=lambda r: (r["date"], r.get("published_at", ""), r["tag"]), reverse=True)
            major = highlight_major_releases and any(map(is_major, ordered))
            if highlight_major_releases and when == latest:
                count = sum(map(len, groups.values()))
                version = ordered[0]["tag"]
                if text_width(version) > 80:
                    version = version[:6] + "..."
                summary = f"{version} · {count} release" + ("s" if count != 1 else "")
            if highlight_major_releases and when != latest and not major:
                continue
            label = next(filter(is_major, ordered))["tag"] if major else ordered[0]["tag"]
            suffix = f" +{len(ordered)-1}" if not highlight_major_releases and len(ordered) > 1 else ""
            if text_width(label + suffix) > 224:
                label = label[:16] + "..."
            label += suffix
            width = text_width(label) + 10
            # Reserve the whole connector and label, including the elbow.
            direction = -1 if xx > 498 else 1
            if show_today and 0 < direction * (tx - xx) < width + 36:
                if 204 <= xx - direction * (width + 30) <= 792:
                    direction *= -1
            edge = xx + direction * 30
            far = edge + direction * width
            left, right = sorted((xx, far))
            if not 204 <= far <= 792 or (show_today and 26 <= direction*(tx-xx) <= width+36):
                continue
            # Most recent marker goes below when a nearby major is above.
            pair = when == latest and any(0 < xx-x(d) < width+30 and
                                          (not highlight_major_releases or any(map(is_major, rs)))
                                          for d, rs in groups.items())
            for lane in ((1, 0) if pair else (0, 1)):
                if all(right <= l or left >= r for l, r in lanes[lane]):
                    lanes[lane].append((left, right))
                    labels.append((xx, direction, lane, label, gold if major else fg))
                    break
        if (p.get("end") or p.get("start") or start) < start and not summary:
            summary = f"Last activity · {p.get('end') or p['start']}"
        wrapped = len(wrap_project_name(p["name"])) > 1
        y = cursor + (20 if lanes[0] else 6)
        sep = y + max(37 if lanes[1] else 18, 18 + 7*wrapped + 14*bool(summary))
        rows.append((p, y, groups, labels, summary, sep))
        cursor = sep + 6
    bottom = max(112, cursor)
    private_visible = show_private_badge and any(row[0].get("private") for row in rows)
    marker_row = show_release_markers or show_archived or private_visible
    height = bottom + 40 + 23 * marker_row + 25 * show_commit_density
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="820" height="{height}" viewBox="0 0 820 {height}" role="img" aria-label="Project development timeline">',
           f'<rect x="1" y="1" width="818" height="{height-2}" rx="12" fill="{bg}" stroke="{grid}"/>',
           f'<defs><pattern id="no-commits" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="6" height="6" fill="{bg}"/><path d="M0 0V6" stroke="{blue}" stroke-width="2" opacity=".5"/></pattern></defs>',
           f'<g font-family="Arial,sans-serif" fill="{fg}">',
           '<text x="24" y="27" font-size="19" font-weight="bold">Project Development Timeline</text>',
           f'<text x="24" y="44" font-size="12" fill="{muted}">{period_label}</text>']
    if annual:
        ticks = [date(start.year, m, 1) for m in range(1, 13)]
    else:
        step = max(1, (end.year-start.year+11)//12)
        ticks = [date(y, 1, 1) for y in range(start.year, end.year, step)]
    for tick, nxt in zip(ticks, ticks[1:]+[end]):
        xx = x(tick)
        out.append(f'<line x1="{xx:.1f}" x2="{xx:.1f}" y1="74" y2="{bottom}" stroke="{grid}" stroke-dasharray="3 4"/>')
        out.append(f'<text x="{(xx+x(nxt))/2:.1f}" y="65" text-anchor="middle" font-size="11" fill="{muted}">{tick.strftime("%b") if annual else tick.year}</text>')
    out.append(f'<line x1="792" x2="792" y1="74" y2="{bottom}" stroke="{grid}" stroke-dasharray="3 4"/>')
    tx = x(today)
    if show_today:
        out.append(f'<line id="today-marker" x1="{tx:.1f}" x2="{tx:.1f}" y1="74" y2="{bottom}" stroke="{gold}" stroke-dasharray="3 3"/>')
        out.append(f'<text x="{tx:.1f}" y="49" text-anchor="{"end" if tx > 750 else "start"}" font-size="10" fill="{gold_text}">Today</text>')
    for p, y, groups, labels, summary, sep in rows:
        # Interrupt Today only where a marker or its leader crosses it.
        if show_today and (any(abs(x(d)-tx) <= 9 for d in groups) or
                           any(0 < direction*(tx-xx) <= 30 for xx, direction, *_ in labels)):
            out.append(f'<rect class="today-break" x="{tx-1:.1f}" y="{y-16}" width="2" height="44" fill="{bg}"/>')
        name = p["name"]
        locked = show_private_badge and p.get("private")
        archived = show_archived and (p.get("archived") or p.get("status") == "archived")
        if locked:
            out.append(lock_icon(8, y-7 if archived else y))
        if archived:
            out.append(f'<path transform="translate(8 {y+6 if locked else y})" d="M0 1H12V4H0Z M1 4V11H11V4 M4 7H8" fill="none" stroke="{muted}"><title>Archived</title></path>')
        lines = wrap_project_name(name)
        out.append(f'<text x="24" y="{y+10 if len(lines)==1 else y+3}" font-size="12"><title>{escape(name)}</title>')
        for i, line in enumerate(lines):
            out.append(f'<tspan x="24" dy="{0 if i==0 else 14}">{escape(line)}</tspan>')
        out.append('</text>')
        if summary:
            out.append(f'<text x="24" y="{y+(31 if len(lines)>1 else 24)}" font-size="11" fill="{muted}">{escape(summary)}</text>')
        first, last = p.get("start"), p.get("end")
        if (last or first or start) < start:
            # Retain the label without drawing a false continuation in January.
            pass
        elif first is None and last is None:
            out.append(f'<text x="224" y="{y+10}" font-size="11" fill="{muted}">Dates unavailable</text>')
        else:
            left = min(787, x(first or last))
            right = min(792, max(left+5, x(last or first)))
            period = f"{first or 'unknown'} to {last or 'unknown'}"
            fill = blue
            if show_commit_density and not p.get("private") and p.get("daily_commits"):
                stops = list(weekly_stops(p["daily_commits"], start, end,
                                          first or start, last or end, density_style))
                if stops:
                    fill = f"url(#density-{y})"
                    out.append(f'<defs><linearGradient id="density-{y}" gradientUnits="userSpaceOnUse" x1="204" x2="792">')
                    for offset, opacity in stops:
                        out.append(f'<stop offset="{offset:.8f}" stop-color="{blue}" stop-opacity="{opacity:.4f}"/>')
                    out.append('</linearGradient></defs>')
            if first and first < start:
                out.append(f'<path d="M204 {y} H{right:.1f} V{y+12} H204 L196 {y+6} Z" fill="{fill}"><title>{period}</title></path>')
            else:
                out.append(f'<rect x="{left:.1f}" y="{y}" width="{right-left:.1f}" height="12" rx="4" fill="{fill}"><title>{period}</title></rect>')
            for gap_start, gap_end in (p.get("commit_gaps", []) if show_commit_gaps else []):
                gl, gr = max(left, x(gap_start)), min(right, x(gap_end))
                if first and first < start and gap_start < start < gap_end:
                    out.append(f'<path d="M204 {y} L196 {y+6} L204 {y+12} Z" fill="url(#no-commits)" stroke="{blue}" stroke-opacity=".45"/>')
                if gr > gl:
                    out.append(f'<rect x="{gl:.1f}" y="{y}" width="{gr-gl:.1f}" height="12" fill="url(#no-commits)" stroke="{blue}" stroke-opacity=".45"><title>No commits: {gap_start} to {gap_end}</title></rect>')
        for xx, direction, lane, label, ink in labels:
            ly = y + (24 if lane else -12)
            anchor = "end" if direction < 0 else "start"
            out.append(f'<path d="M{xx:.1f} {y+6} L{xx+direction*18:.1f} {ly} H{xx+direction*26:.1f}" fill="none" stroke="{ink}" stroke-width="1"/>')
            out.append(f'<text x="{xx+direction*30:.1f}" y="{ly+4}" font-size="11" text-anchor="{anchor}" fill="{gold_text if ink == gold else ink}">{escape(label)}</text>')
        for when, releases in groups.items():
            xx = x(when)
            title = escape(", ".join(f'{r["tag"]} ({r["date"]})' for r in releases))
            if highlight_major_releases and any(map(is_major, releases)):
                out.append(f'<path d="M{xx:.1f} {y-1} l7 7 -7 7 -7 -7 Z" fill="{major_fill}" stroke="{fg}"><title>Major release: {title}</title></path>')
                continue
            out.append(f'<path d="M{xx:.1f} {y+2} l4 4 -4 4 -4 -4 Z" fill="{bg}" stroke="{fg}" stroke-width="1.6"><title>{title} | {when}</title></path>')
        out.append(f'<line x1="24" x2="792" y1="{sep}" y2="{sep}" stroke="{grid}" opacity=".3"/>')
    if not rows:
        out.append('<text x="24" y="98" font-size="13">No matching repositories.</text>')
    ly = bottom + 24
    out.append(f'<line x1="24" x2="796" y1="{bottom+5}" y2="{bottom+5}" stroke="{grid}"/>')
    out.append(f'<g id="legend" fill="{muted}" font-size="12">')

    def item(column, icon, label):
        x0 = (40, 258, 475, 648)[column]
        out.append(f'<g transform="translate({x0} {ly})">{icon}</g><text x="{x0+32}" y="{ly+4}">{label}</text>')

    item(0, f'<rect y="-5" width="22" height="10" rx="3" fill="{blue}"/>', "Project period")
    if show_commit_gaps:
        item(1, f'<rect y="-5" width="22" height="10" fill="url(#no-commits)" stroke="{blue}"/>', "No commits")
    item(2 if show_commit_gaps else 1, f'<path d="M4 -5H22V5H4L-2 0Z" fill="{blue}"/>', "Continued from earlier period")
    if marker_row:
        ly += 23
        column = 0
        if show_release_markers:
            item(0, f'<path d="M11 -4 l4 4 -4 4 -4 -4 Z" fill="{bg}" stroke="{fg}" stroke-width="1.6"/>',
                 "Regular release" if highlight_major_releases else "Release")
            column = 1
            if highlight_major_releases:
                item(1, f'<path d="M11 -7 l7 7 -7 7 -7 -7 Z" fill="{major_fill}" stroke="{fg}"/>', "Major release")
                column = 2
        if show_archived:
            item(column, f'<path transform="translate(5 -6)" d="M0 1H12V4H0Z M1 4V11H11V4 M4 7H8" fill="none" stroke="{muted}"/>', "Archived")
            column += 1
        if private_visible:
            item(column, lock_icon(5, -6), "Private")
    if show_commit_density:
        ly += 25
        floor = DENSITY_MIN[density_style]
        out.append(f'<text x="40" y="{ly+4}">Weekly commits</text>')
        out.append('<defs><linearGradient id="weekly-scale">')
        for k in range(5):
            out.append(f'<stop offset="{k*25}%" stop-color="{blue}" stop-opacity="{floor+(1-floor)*k/4:.4f}"/>')
        out.append('</linearGradient></defs>')
        out.append(f'<rect x="180" y="{ly-5}" width="160" height="10" rx="3" fill="url(#weekly-scale)"/>')
        for k, label in enumerate(("1–5", "6–15", "16–30", "31–50", "51+")):
            x0 = 367 + 86*k
            out.append(f'<rect x="{x0}" y="{ly-5}" width="17" height="10" rx="2" fill="{blue}" opacity="{floor+(1-floor)*k/4:.4f}"/>')
            out.append(f'<text x="{x0+23}" y="{ly+4}">{label}</text>')
    out.append('</g>')
    return "\n".join(out + ["</g></svg>"]) + "\n"

RENDER_FLAGS = ("show_commit_density", "show_archived", "show_private_badge",
                "highlight_major_releases", "keep_past_projects")
FLAGS = (*RENDER_FLAGS, "show_release_markers", "show_version_labels",
         "include_prereleases", "show_commit_gaps")
CONFIG_KEYS = {*FLAGS, "theme", "density_style", "inactivity_days", "period",
               "start_year", "end_year", "projects", "private_projects",
               "include", "exclude", "$schema"}


def read_config_json(raw, source):
    def unique_object(pairs):
        obj = {}
        for key, value in pairs:
            if key in obj:
                raise ValueError(f"{source}: duplicate JSON key")
            obj[key] = value
        return obj

    try:
        return json.loads(raw, object_pairs_hook=unique_object)
    except json.JSONDecodeError as exc:
        raise ValueError(f"{source}: invalid JSON at line {exc.lineno}, column {exc.colno}") from exc


def check_keys(settings, allowed, scope):
    for index, key in enumerate(settings, 1):
        if key not in allowed:
            # Suggest only known keys. Never write arbitrary secret fields into logs.
            match = get_close_matches(key, allowed, n=1)
            hint = f" Did you mean '{match[0]}'?" if match else ""
            raise ValueError(f"{scope}: unknown setting #{index}.{hint}")


def validate_config(config, today):
    configure([], config)  # Check the filter and override containers before discovery.
    overrides = config.get("projects", {})
    check_keys(config, CONFIG_KEYS, "config")
    private_selection(config)
    if config.get("theme", "dark") not in ("dark", "light"):
        raise ValueError("theme must be dark or light")
    for key in FLAGS:
        if key in config and not isinstance(config[key], bool):
            raise ValueError(f"{key} must be a boolean")
    threshold = config.get("inactivity_days", 30)
    if type(threshold) is not int or not 1 <= threshold <= 366:
        raise ValueError("inactivity_days must be an integer from 1 to 366")
    style = config.get("density_style", "balanced")
    if not isinstance(style, str) or style not in DENSITY_MIN:
        raise ValueError("density_style must be soft, balanced or strong")
    timeline_bounds([], config, today)
    seen = set()
    for index, (repo, settings) in enumerate(overrides.items(), 1):
        if not valid_label(repo) or repo.lower() in seen:
            raise ValueError(f"projects entry #{index}: empty or duplicate repository name")
        seen.add(repo.lower())
        try:
            if isinstance(settings, dict):
                check_keys(settings, {"name", "start", "end", "status", "color"}, "override")
            project_settings({"name": repo}, settings)
        except ValueError as exc:
            raise ValueError(f"projects entry #{index}: {exc}") from exc


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("owner")
    parser.add_argument("--include", nargs="+", help="Only include these repository names or unique private aliases")
    parser.add_argument("--theme", choices=["dark", "light"])
    parser.add_argument("--output", default="timeline.svg")
    parser.add_argument("--config", type=Path)
    parser.add_argument("--validate-config", action="store_true",
                        help="Check --config locally without GitHub access or SVG output")
    parser.add_argument("--releases", action="store_true", help="Fetch release markers and infer status")
    args = parser.parse_args()
    if args.validate_config and args.config is None:
        parser.error("--validate-config requires --config")
    if not re.fullmatch(r"[A-Za-z0-9-]+", args.owner):
        parser.error("Invalid GitHub username")
    try:
        config = read_config_json(args.config.read_text(encoding="utf-8"), "config") if args.config else {}
        if not isinstance(config, dict):
            raise ValueError("Configuration must be an object")
        private_config = os.getenv("TIMELINE_PRIVATE_PROJECTS")
        today = datetime.now(timezone.utc).date()
        validate_config(config, today)
        if private_config:
            config["private_projects"] = read_config_json(private_config, "TIMELINE_PRIVATE_PROJECTS")
            private_selection(config)
        if args.validate_config:
            print("Configuration valid. Repository access and dates were not queried.")
            return
        projects = collect(args.owner) + collect_selected_private(args.owner, config)
        projects = configure(projects, config, cli_include=args.include)
        theme = args.theme or config.get("theme", "dark")
        markers = args.releases and config.get("show_release_markers", True)
        if markers:
            projects = add_releases(args.owner, projects)
            if not config.get("include_prereleases", True):
                for project in projects:
                    project["releases"] = [r for r in project.get("releases", []) if not r["prerelease"]]
        threshold = config.get("inactivity_days", 30)
        show_gaps = config.get("show_commit_gaps", True)
        bounds = timeline_bounds(projects, config, today)
        options = {key: config.get(key, False) for key in RENDER_FLAGS}
        style = config.get("density_style", "balanced")
        options["density_style"] = style
        options["retained_repositories"] = annual_carryover(projects, config, bounds[0], args.include)
        if show_gaps or options["show_commit_density"]:
            projects = add_commit_gaps(args.owner, projects, threshold, bounds)
    except (ValueError, OSError, RuntimeError) as exc:
        parser.error(str(exc))
    svg = render(projects, theme, config.get("show_version_labels", True), bounds,
                 show_commit_gaps=show_gaps, show_release_markers=markers, **options)
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(svg, encoding="utf-8")

if __name__ == "__main__":
    main()
