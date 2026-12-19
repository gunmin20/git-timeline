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

def api(path):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "GitTimeline"}
    token = os.getenv("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = "Bearer " + token
    with urlopen(Request("https://api.github.com/" + path, headers=headers), timeout=30) as response:
        return json.load(response)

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
                             "end": day(repo["pushed_at"]), "archived": repo["archived"]})
        if len(repos) < 100:
            return projects
    raise RuntimeError("Repository pagination limit exceeded")

def render(projects, theme="dark"):
    bg, fg, muted, grid = ("#0d1117", "#e6edf3", "#8b949e", "#30363d") if theme == "dark" else ("#ffffff", "#24292f", "#57606a", "#d0d7de")
    projects = sorted(projects, key=lambda p: (p["start"], p["name"]))
    today = datetime.now(timezone.utc).date()
    start = min((p["start"] for p in projects), default=today)
    end = max([today, start] + [p["end"] for p in projects])
    span = max(1, (end-start).days)
    def x(d):
        return 220 + 540 * (d-start).days / span
    height = 110 + 34 * max(1, len(projects))
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="800" height="{height}" viewBox="0 0 800 {height}" role="img" aria-label="Project development timeline">',
           f'<rect width="800" height="{height}" rx="12" fill="{bg}" stroke="{grid}"/>',
           f'<g font-family="Arial,sans-serif" fill="{fg}">',
           '<text x="24" y="30" font-size="20" font-weight="bold">Project Development Timeline</text>',
           f'<text x="24" y="51" font-size="11" fill="{muted}">Repository creation to last push (UTC)</text>']
    for i in range(5):
        d = date.fromordinal(start.toordinal() + round(span*i/4))
        xx = x(d)
        out.append(f'<line x1="{xx:.1f}" x2="{xx:.1f}" y1="78" y2="{height-20}" stroke="{grid}" stroke-dasharray="3 4"/>')
        out.append(f'<text x="{xx:.1f}" y="72" text-anchor="middle" font-size="10" fill="{muted}">{d.isoformat()}</text>')
    for i, p in enumerate(projects):
        y = 94 + i*34
        name = p["name"]
        label = name if len(name) <= 25 else name[:22] + "..."
        color = muted if p.get("archived") else "#58a6ff"
        left = x(p["start"])
        width = max(3, x(max(p["start"], p["end"]))-left)
        out.append(f'<text x="24" y="{y+12}" font-size="12"><title>{escape(name)}</title>{escape(label)}</text>')
        out.append(f'<rect x="{left:.1f}" y="{y}" width="{width:.1f}" height="16" rx="4" fill="{color}"><title>{p["start"]} to {p["end"]}</title></rect>')
    if not projects:
        out.append('<text x="24" y="106" font-size="13">No matching public repositories.</text>')
    return "\n".join(out + ["</g></svg>"]) + "\n"

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("owner")
    parser.add_argument("--include", nargs="+", help="Only include these repository names")
    parser.add_argument("--theme", choices=["dark", "light"], default="dark")
    parser.add_argument("--output", default="timeline.svg")
    args = parser.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9-]+", args.owner):
        parser.error("Invalid GitHub username")
    projects = collect(args.owner)
    if args.include:
        projects = [p for p in projects if p["name"].lower() in {n.lower() for n in args.include}]
    svg = render(projects, args.theme)
    Path(args.output).write_text(svg, encoding="utf-8")

if __name__ == "__main__":
    main()
