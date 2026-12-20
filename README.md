# GitTimeline

Generate project development timelines for GitHub profiles as standalone SVG images. No external dependencies or hosted image service required.

![Example project timeline](timeline.svg)

By default, GitTimeline shows public, non-empty repositories that are not forks. You can opt in to [selected private projects](#selected-private-projects) using public aliases. Bars run from repository creation to the last push in UTC unless you [override the dates](#manual-project-dates). They do not track continuous activity or the first commit.

## Install on a GitHub profile

1. Open `docs/index.html` locally or serve the `docs` folder through GitHub Pages. Load your public repositories and customize the selection.
2. Save `config.json` at the root of your profile repository (`OWNER/OWNER`) and `gittimeline.yml` in its `.github/workflows/` directory. To host the SVG in a different public repository under your account, enter its name in **SVG repository** and save both files there.
3. Commit both files, then open **Actions > Update GitTimeline > Run workflow**. The workflow needs `contents: write` to commit the SVG.
4. After the run succeeds, paste the generated Markdown into your profile README. For the default setup, replace both occurrences of `YOUR_USERNAME` below. Adjust the branch if your default branch differs from `main`.

```markdown
![Project timeline](https://raw.githubusercontent.com/YOUR_USERNAME/YOUR_USERNAME/main/timeline.svg)
```

The configurator saves unchecked public repositories in an exclusion list, so newly created eligible repositories appear automatically. The preview uses illustrative dates for private projects and omits release markers. The browser never requests a token and is subject to GitHub's unauthenticated API limits.

## Run locally

Requires Python 3.10+.

```sh
python timeline.py YOUR_USERNAME --output timeline.svg
python timeline.py YOUR_USERNAME --include project-one project-two --theme light
```

Optional: set `GITHUB_TOKEN` in your environment to increase GitHub API limits. Never commit tokens.

Archived repositories are gray by default. Use `--releases` to include published release markers.

## Configuration

Copy `config.example.json` to `config.json`, edit the repository names, then run:

```sh
python timeline.py YOUR_USERNAME --config config.json
```

- `include`: optional allowlist (empty means all eligible repositories).
- `exclude`: repository names to hide, taking precedence over `include`. The generator on main also accepts private display aliases here. The v1.0.0 action matches repository names only.
- `theme`: dark or light; CLI --theme overrides this setting.
- `projects`: per-repository display name, status and optional #RRGGBB color.
- `inactive_days`: positive integer, default 90. The age is measured in UTC calendar days from GitHub's last push, using creation when the push timestamp is null. Manual date overrides only change the displayed interval.

### Development status

Bars and row labels show development status. Set `projects.<repository>.status` to override automatic selection. A custom color always wins.

| Label | Configuration | Automatic rule |
| --- | --- | --- |
| Developing | `development` | At most 90 days since the last push by default |
| Inactive | `inactive` | More than the configured threshold |
| Completed | `completed` | Manual only |
| Archived | `archived` | GitHub archive flag takes priority over activity |

Existing explicit `paused`, `pre-release` and `released` settings keep their v1 labels and colors. Remove these overrides to switch to activity-based status. They do not create markers. A release alone never implies completion.

Private repositories are excluded by default.

## Release markers and automation

Run `python timeline.py YOUR_USERNAME --releases` to fetch published releases and draw diamond markers. Draft releases are excluded. Purple diamonds indicate prereleases and green diamonds indicate releases. Fetching milestones never changes the status or color of a bar.

The generated workflow runs daily at 03:17 UTC or on manual dispatch. It commits `timeline.svg` only when the image changes.

## Reusable GitHub Action

This preview pins the [example workflow](examples/use-gittimeline.example.yml) and browser export to `gunmin20/git-timeline@c7ed1451de1228815b7021c56c59719c283d9ac2`. Existing installations pinned to v1.0.0 keep the previous behavior. To try the new statuses, update the action reference before using the new settings. To install manually, copy the example into the destination repository's `.github/workflows/` directory. The example is named **Generate profile timeline** and defaults to the repository owner.

The [composite action](action.yml) reads `config.json` when present and creates any missing directories for the output file. Use `contents: read` for generation alone. The commit step requires `contents: write`. The smoke test invokes the local action and checks its SVG output.

## Selected private projects

Optional: create a fine-grained personal access token restricted to the selected repositories with Metadata read access. Store it as the Actions secret TIMELINE_PRIVATE_TOKEN.

Create another Actions secret TIMELINE_PRIVATE_PROJECTS containing a JSON object mapping repository names to public display aliases, for example:

```json
{"private-demo": "Upcoming Project"}
```

The configurator exports the mapping separately and enables the `private-token` and `private-projects` inputs when you select private projects. If using the example workflow, uncomment both inputs.

Do not put confidential repository names in a public config file. Locally, the same JSON can be supplied through the environment or the private_projects config field. Include/exclude filters still apply.

The public SVG reveals the selected alias, creation date, last push date and status. Private release tags and source code are not fetched. Removing a selection does not erase previously published SVGs from Git history. Never select a project whose metadata must remain confidential.

## Manual project dates

Repository creation and last-push dates are used by default. To show a more accurate development period, override dates per repository in `config.json`:

```json
{
  "projects": {
    "my-game": {
      "name": "My Game",
      "start": "2025-08-01",
      "end": "2026-02-15"
    }
  }
}
```

Dates must use `YYYY-MM-DD`, and the end date cannot precede the start date. These overrides change only the displayed timeline; they do not modify GitHub repository metadata.


Either endpoint may be set independently. The other keeps its GitHub value. If a legacy input has only one known date, a minimum-width bar marks it and the tooltip identifies the unknown endpoint. Rows without dates show "Dates unavailable". A null GitHub push timestamp defaults to the creation date.

## Tests

```sh
python -m unittest -v
```

The SVG includes a UTC Today marker, inward-aligned date labels and tooltips for exact dates. The browser CI checks text bounds in Chromium and uploads a screenshot for visual review.

### Local Chromium checks

With Node.js installed, run these commands from the repository root:

```sh
npm install --no-save playwright yaml
npx playwright install chromium
node scripts/test-svg-render.mjs timeline.svg
node scripts/test-configurator.mjs
```

## License

[MIT](LICENSE)
