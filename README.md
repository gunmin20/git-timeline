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

## Tests

```sh
python -m unittest -v
```

## License

MIT
