# GitTimeline changelog

Release dates use UTC. Each published version links to its release notes.

## [v1.6.0](https://github.com/gunmin20/git-timeline/releases/tag/v1.6.0)

- Automatic annual charts retain projects active in the previous calendar year. Explicitly selected projects remain visible with their last activity date and no invented January activity. Set `keep_past_projects` to `false` to keep the earlier filtering behavior or `true` to retain all selected projects.
- Choose a retention mode in the web configurator and pin individual public projects. Upgrade the workflow once, then save the configuration after changing modes.
- Select private repositories by unique public alias in `include` and `--include`. Exclusions take precedence.
- Check settings before generation with `python timeline.py YOUR_USERNAME --config config.json --validate-config`. Unknown keys, duplicate JSON fields, blank filter entries and invalid project overrides can now stop an upgrade.
- Added contributor and security guides, issue forms and a pull request template.

## [v1.5.0](https://github.com/gunmin20/git-timeline/releases/tag/v1.5.0) · 2026-12-29

Added per-project release summaries, thinner label connectors, private project locks and a legend that adapts to the visible chart.

## [v1.4.0](https://github.com/gunmin20/git-timeline/releases/tag/v1.4.0) · 2026-12-28

Introduced weekly commit gradients with three contrast presets, hatching on continuation arrows, archive icons and major release markers.

## [v1.3.0](https://github.com/gunmin20/git-timeline/releases/tag/v1.3.0) · 2026-12-22

Added multi-year and all-time views. Release markers and commit activity now follow the selected period.

## [v1.2.0](https://github.com/gunmin20/git-timeline/releases/tag/v1.2.0) · 2026-12-21

Improved private project setup and duplicate detection. A failed private repository request now produces a redacted warning so other projects can render.

## [v1.1.4](https://github.com/gunmin20/git-timeline/releases/tag/v1.1.4) · 2026-12-21

Reduced label size and improved clearance around the Today line.

## [v1.1.3](https://github.com/gunmin20/git-timeline/releases/tag/v1.1.3) · 2026-12-21

Clustered overlapping releases and preserved individual tags and dates in SVG tooltips.

## [v1.1.2](https://github.com/gunmin20/git-timeline/releases/tag/v1.1.2) · 2026-12-21

Grouped same-day releases, used publication time to pick the latest tag and limited labels to two lanes.

## [v1.1.1](https://github.com/gunmin20/git-timeline/releases/tag/v1.1.1) · 2026-12-21

Reduced vertical spacing and bar thickness while preserving the 820-pixel width.

## [v1.1.0](https://github.com/gunmin20/git-timeline/releases/tag/v1.1.0) · 2026-12-21

Introduced the annual timeline layout and support for excluding projects by public alias.

## [v1.0.0](https://github.com/gunmin20/git-timeline/releases/tag/v1.0.0) · 2026-12-20

Launched daily SVG timelines for GitHub profiles with browser-based configuration and GitHub Actions.
