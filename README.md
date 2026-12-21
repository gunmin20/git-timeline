# GitTimeline

Turn your GitHub repositories into a visual project development timeline for your profile README.

GitTimeline generates standalone SVG images using Python and GitHub Actions. No external Python packages or hosted image service are required.

[**Open the online configurator**](https://gunmin20.github.io/git-timeline/) · [Latest release](https://github.com/gunmin20/git-timeline/releases/latest) · [Report an issue](https://github.com/gunmin20/git-timeline/issues)

![Example project timeline](timeline.svg)

## Features

- Visualize repository development periods and published releases.
- Automatically include eligible public repositories or choose specific projects.
- Display selected private projects using public aliases (optional).
- Show gaps between observed commits and customize project names and dates.
- Choose dark or light themes.
- Automatically refresh your SVG using GitHub Actions.
- Generate configuration and workflow files using the web configurator.

## Quick start — no local installation required

1. Create a public GitHub profile repository named exactly after your username, if you do not already have one (for example, `alice/alice`).
2. Open the [GitTimeline configurator](https://gunmin20.github.io/git-timeline/) and enter **your own GitHub username**, not the author's username.
3. Load your repositories, select the projects to display, and customize the appearance.
4. Export the configuration and workflow files. Upload them to your profile repository using the following paths:

   ```text
   YOUR_USERNAME/
   ├── README.md
   ├── config.json
   └── .github/
       └── workflows/
           └── gittimeline.yml
   ```

5. In your repository, open **Actions → Update GitTimeline → Run workflow**. Wait for the workflow to finish and generate the SVG.
6. Copy the Markdown provided by the configurator into your profile README.

Your timeline will then update automatically each day. You do not need to fork this repository or create a personal access token for public repositories.

> If the workflow cannot commit the SVG, check that GitHub Actions is enabled and the workflow has `contents: write` permission. If you use a separate public SVG repository, upload the configuration and workflow there instead.

## How the timeline works

By default, GitTimeline shows public, non-empty repositories that are not forks. You can opt in to [selected private projects](#selected-private-projects) using public aliases. Bars run from repository creation to the last push in UTC unless you [override the dates](#manual-project-dates). The annual view uses January–December of the current UTC year. Projects ending before January are hidden; continuing projects have a left arrow. Bars indicate repository lifetime, not continuous activity.

## Install on a GitHub profile

1. Open the [online configurator](https://gunmin20.github.io/git-timeline/), open `docs/index.html` locally, or serve the `docs` folder through GitHub Pages. Load your public repositories and customize the selection.
2. Save `config.json` at the root of your profile repository (`OWNER/OWNER`) and `gittimeline.yml` in its `.github/workflows/` directory. To host the SVG in a different public repository under your account, enter its name in **SVG repository** and save both files there.
3. Commit both files, then open **Actions > Update GitTimeline > Run workflow**. The workflow needs `contents: write` to commit the SVG.
4. After the run succeeds, paste the generated Markdown into your profile README. For the default setup, replace both occurrences of `YOUR_USERNAME` below. Adjust the branch if your default branch differs from `main`.

```markdown
![Project timeline](https://raw.githubusercontent.com/YOUR_USERNAME/YOUR_USERNAME/main/timeline.svg)
```

The configurator saves unchecked public repositories in an exclusion list, so newly created eligible repositories appear automatically. The preview uses illustrative dates for private projects and optionally loads public release and commit details using the Load activity details button. The browser never requests a token and is subject to GitHub's unauthenticated API limits.

## Run locally

Requires Python 3.10+.

```sh
python timeline.py YOUR_USERNAME --output timeline.svg
python timeline.py YOUR_USERNAME --include project-one project-two --theme light
```

Optional: set `GITHUB_TOKEN` in your environment to increase GitHub API limits. Never commit tokens.

All project bars use the same theme-specific blue. Use `--releases` to include published release markers.

## Configuration

Copy `config.example.json` to `config.json`, edit the repository names, then run:

```sh
python timeline.py YOUR_USERNAME --config config.json
```

- `include`: optional allowlist (empty means all eligible repositories).
- `exclude`: repository names to hide, taking precedence over `include`. Private display aliases are also accepted.
- `theme`: dark or light; CLI --theme overrides this setting.
- `projects`: per-repository display name and optional date overrides. Legacy status and color settings are accepted but no longer affect rendering.
- `show_release_markers`, `show_version_labels`, `include_prereleases`: boolean options, default true.
- `show_commit_gaps`: boolean, default true.
- `inactivity_days`: minimum gap between observed default-branch commit dates, default 30 (1–366). Hatched intervals are bounded by two commits, not inferred from the last push. Other branches are not inspected.

Private repositories are excluded by default.

## Release markers and automation

Run `python timeline.py YOUR_USERNAME --releases` to fetch published releases and draw diamond markers. Draft releases are excluded. Release tags appear above hollow diamonds. Same-day releases and releases whose diamonds overlap (less than 12 SVG units from the newest marker, approximately seven days) share a marker and show the most recently published tag plus the number of additional releases (for example, `v1.1.4 +3`). Arbitrary tag names are supported. At most two label lanes are used per project; recent dates take priority, and all markers retain full tag and date tooltips.

The generated workflow runs daily at 03:17 UTC or on manual dispatch. It commits `timeline.svg` only when the image changes.

## Reusable GitHub Action

The [example workflow](examples/use-gittimeline.example.yml) and the configurator both use `gunmin20/git-timeline@v1.2.0`. To install manually, copy the example into the destination repository's `.github/workflows/` directory. The example is named **Generate profile timeline** and defaults to the repository owner.

The [composite action](action.yml) reads `config.json` when present and creates any missing directories for the output file. Use `contents: read` for generation alone. The commit step requires `contents: write`. The smoke test invokes the local action and checks its SVG output.

## Selected private projects

Optional: create a fine-grained personal access token restricted to the selected repositories with Metadata read access. Store it as the Actions secret TIMELINE_PRIVATE_TOKEN.

Create another Actions secret TIMELINE_PRIVATE_PROJECTS containing a JSON object mapping repository names to public display aliases, for example:

```json
{"private-demo": "Upcoming Project"}
```

The configurator exports the mapping separately and enables the `private-token` and `private-projects` inputs when you select private projects. If using the example workflow, uncomment both inputs.

The configurator provides direct links to token creation and destination repository secrets, plus copy controls for both secret names. If a selected private repository API request fails, GitTimeline skips that entry and prints its selection number and HTTP status without its name or token. Other projects continue to render; inspect warnings because skipped rows disappear from the generated SVG. Invalid configuration and missing tokens still fail generation.

Do not put confidential repository names in a public config file. Locally, the same JSON can be supplied through the environment or the private_projects config field. Include/exclude filters still apply.

The public SVG reveals the selected alias, creation date and last push date. Private release tags, commit history and source code are not fetched. Removing a selection does not erase previously published SVGs from Git history. Never select a project whose metadata must remain confidential.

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

The SVG includes a UTC Today marker, monthly labels and tooltips for exact dates. The browser CI checks text bounds in Chromium and uploads a screenshot for visual review.

### Local Chromium checks

With Node.js installed, run these commands from the repository root:

```sh
npm install --no-save playwright yaml
npx playwright install chromium
node scripts/test-svg-render.mjs timeline.svg
node scripts/test-configurator.mjs
```

## License

GitTimeline is free and open-source software released under the [MIT License](LICENSE).

You are free to:

- Use GitTimeline for personal and commercial projects.
- Copy, modify, and integrate it into your own projects.
- Publish, distribute, sublicense, or sell copies of the software.

The original copyright and license notice must be included in all copies or substantial portions of the software. The software is provided **as is**, without warranty, and the authors and copyright holders are not liable for claims, damages, or other liability arising from its use.

Copyright © 2026 gunmin20.

See the [full MIT License](LICENSE) for the legally applicable terms.
