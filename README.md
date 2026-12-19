# GitTimeline

Generate project development timelines for GitHub profiles as standalone SVG images. No external dependencies or hosted image service required.

## Quick start

Requires Python 3.10+.

```sh
python timeline.py YOUR_USERNAME --output timeline.svg
python timeline.py YOUR_USERNAME --include project-one project-two --theme light
```

Optional: set `GITHUB_TOKEN` in your environment to increase GitHub API limits. Never commit tokens.

The current MVP shows repository creation through last push in UTC, not first commit or continuous development. Public, non-fork, non-empty repositories only. Archived repositories are gray. Release markers are available with --releases.

## Configuration

Copy `config.example.json` to `config.json`, edit the repository names, then run:

```sh
python timeline.py YOUR_USERNAME --config config.json
```

- `include`: optional allowlist (empty means all eligible repositories).
- `exclude`: denylist, takes precedence over include.
- `theme`: dark or light; CLI --theme overrides this setting.
- `projects`: per-repository display name, status and optional #RRGGBB color.
- Status values: development, pre-release, released, paused, archived. Explicit statuses override automatic inference when --releases is enabled. Custom colors override status colors.

Private repositories remain excluded.

## Release markers and automation

Run `python timeline.py YOUR_USERNAME --releases` to fetch published releases and draw diamond markers. Draft releases are excluded. The latest published release determines the default status unless overridden.

The included Generate timeline workflow runs daily at 03:17 UTC and can be triggered manually from Actions. It uses config.json when present and commits timeline.svg only when changed. The repository must permit Actions to write contents.

After the first successful run, embed the generated SVG in your profile README:

```markdown
![Project timeline](https://raw.githubusercontent.com/YOUR_USERNAME/git-timeline/main/timeline.svg)
```

The dates still represent repository creation and last push, not first commit or continuous development.

## Tests

```sh
python -m unittest -v
```

## License

MIT
