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

Private repositories are excluded by default.

## Release markers and automation

Run `python timeline.py YOUR_USERNAME --releases` to fetch published releases and draw diamond markers. Draft releases are excluded. The latest published release determines the default status unless overridden.

The included Generate timeline workflow runs daily at 03:17 UTC and can be triggered manually from Actions. It uses config.json when present and commits timeline.svg only when changed. The repository must permit Actions to write contents.

After the first successful run, embed the generated SVG in your profile README:

```markdown
![Project timeline](https://raw.githubusercontent.com/YOUR_USERNAME/git-timeline/main/timeline.svg)
```

The dates still represent repository creation and last push, not first commit or continuous development.

## Selected private projects

Optional: create a fine-grained personal access token restricted to the selected repositories with Metadata read access. Store it as the Actions secret TIMELINE_PRIVATE_TOKEN.

Create another Actions secret TIMELINE_PRIVATE_PROJECTS containing a JSON object mapping repository names to public display aliases, for example:

```json
{"private-demo": "Upcoming Project"}
```

Do not put confidential repository names in a public config file. Locally, the same JSON can be supplied through the environment or the private_projects config field. Include/exclude filters still apply.

The public SVG reveals the selected alias, creation date, last push date and status. Private release tags and source code are not fetched. Removing a selection does not erase previously published SVGs from Git history. Never select a project whose metadata must remain confidential.

## Tests

```sh
python -m unittest -v
```

## License

MIT

## Browser configurator

Open `docs/index.html` locally or enable GitHub Pages from the main branch `/docs` folder. Enter a GitHub username, load public repositories, select projects, customize appearance and download `config.json`. The public selection uses an exclusion list, so newly created public repositories appear automatically. Private projects are entered manually and exported separately as the `TIMELINE_PRIVATE_PROJECTS` secret. Never commit that secret JSON. No token is requested by the browser. The preview is approximate; private dates are illustrative and release markers appear only in generated SVGs. Public API requests are subject to GitHub's unauthenticated rate limits.

## Reusable GitHub Action

The repository includes a composite action in `action.yml`. The action creates missing parent directories for the configured SVG output path. An end-to-end smoke test invokes the action locally and validates the resulting SVG XML. Example workflow: `examples/use-gittimeline.example.yml`.

Copy that example into the consuming repository's `.github/workflows/` directory and set `owner` to the account to analyze. The workflow checks out the consumer repository, invokes GitTimeline, then commits `timeline.svg`. The action itself only reads repository metadata. Set workflow permission `contents: write` only if your own workflow commits the generated image; otherwise use `contents: read`. For private repositories, the fine-grained token needs only Metadata: read access and should be limited to the selected repositories. Never paste tokens into the configurator or commit them.

For private projects, add `TIMELINE_PRIVATE_TOKEN` and `TIMELINE_PRIVATE_PROJECTS` as Actions secrets and pass them to the action inputs. Use a fine-grained token restricted to selected repositories with Metadata read-only permission. The public SVG exposes the configured aliases and repository metadata.

The example uses `@main` for development. For stable production use, pin the action to a published release tag or full commit SHA. The smoke-test workflow runs on pull requests, pushes to main, and manual dispatch; it validates that the composite action produces well-formed SVG output. GitHub Marketplace publication is a separate later step.

The browser configurator can also export a ready-to-use workflow YAML and profile Markdown snippet. The generated workflow expects `config.json` at the root of the consuming repository and writes `timeline.svg` there. The configurator excludes unchecked public repositories; newly created public repositories are included by default on subsequent runs.

For a GitHub profile README, the consuming repository is normally named exactly after the account (for example, `octocat/octocat`). The configurator's Markdown snippet points to `https://raw.githubusercontent.com/OWNER/OWNER/main/timeline.svg`; leave the SVG repository field empty for this setup. If the workflow runs in another public repository under the same account, enter its name in that field. The generated URL assumes the main branch. Commit both files, open Actions → Update GitTimeline → Run workflow, and wait for timeline.svg before copying the Markdown into your profile README.

When private projects are selected in the configurator, the generated workflow activates the `private-token` and `private-projects` inputs. Before running it, add `TIMELINE_PRIVATE_TOKEN` (fine-grained token with Metadata read-only access to only the selected repositories) and `TIMELINE_PRIVATE_PROJECTS` (the separately exported JSON mapping repository names to public aliases) as Actions secrets in the consuming repository. The configurator never asks for or receives a token.

The generated timeline includes a UTC `Today` marker to make the current point in the project history easier to identify.

When using the browser configurator, save its downloaded `config.json` in the same profile repository that contains the generated workflow. This is the repository where the action writes `timeline.svg`; it is not necessary to copy the config into the GitTimeline source repository.

### SVG visual regression test

The `SVG browser render` workflow renders a representative generated timeline in headless Chromium, checks SVG dimensions and verifies that text bounding boxes stay inside the viewBox. It uploads a PNG screenshot as a workflow artifact for visual review.

Date-axis labels align inward at the left and right edges to avoid clipping. Shorter timelines use compact month/day labels while the full ISO date remains available in each tick's SVG tooltip.

Very short repository lifetimes receive a minimum visible bar width, while exact dates remain available in the bar tooltip. The Today label changes alignment near the right edge to reduce collisions with the final date tick.

### Manual project dates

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

### Local Chromium checks

With Node.js installed, run these commands from the repository root:

```sh
npm install --no-save playwright yaml
npx playwright install chromium
node scripts/test-svg-render.mjs timeline.svg
node scripts/test-configurator.mjs
```
