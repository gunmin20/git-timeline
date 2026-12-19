# GitTimeline

Generate project development timelines for GitHub profiles as standalone SVG images. No external dependencies or hosted image service required.

## Quick start

Requires Python 3.10+.

```sh
python timeline.py YOUR_USERNAME --output timeline.svg
python timeline.py YOUR_USERNAME --include project-one project-two --theme light
```

Optional: set `GITHUB_TOKEN` in your environment to increase GitHub API limits. Never commit tokens.

The current MVP shows repository creation through last push in UTC, not first commit or continuous development. Public, non-fork, non-empty repositories only. Archived repositories are gray. Release markers and scheduled image updates are planned.

## Configuration

Copy `config.example.json` to `config.json`, edit the repository names, then run:

```sh
python timeline.py YOUR_USERNAME --config config.json
```

- `include`: optional allowlist (empty means all eligible repositories).
- `exclude`: denylist, takes precedence over include.
- `theme`: dark or light; CLI --theme overrides this setting.
- `projects`: per-repository display name, status and optional #RRGGBB color.
- Status values: development, pre-release, released, paused, archived. These are manually configured, not inferred from releases. Custom colors override status colors.

Private repositories remain excluded.

## Tests

```sh
python -m unittest -v
```

## License

MIT
