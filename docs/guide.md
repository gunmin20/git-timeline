# GitTimeline documentation

[Back to README](../README.md) · [Open configurator](https://gunmin20.github.io/git-timeline/)

## How the timeline works

By default, GitTimeline shows public, non-empty repositories that are not forks. You can opt in to [selected private projects](#selected-private-projects) using public aliases. Bars run from repository creation to the last push in UTC unless you [override the dates](#manual-project-dates). The annual view uses January–December of the current UTC year. In v1.5.0, projects ending before January are hidden. Continuing projects have a left arrow. Bars indicate repository lifetime, not continuous activity.

## Automatic year rollover (development version)

In the development version, the annual view with no fixed `start_year` keeps the January–December axis. When the UTC year changes, earlier rows show their last activity date with no bar until activity resumes. No extra commit history is fetched for those rows.

| Setting | Earlier projects shown after filtering |
| --- | --- |
| Omit `keep_past_projects` | Projects ending in the previous calendar year, plus explicitly selected projects from any earlier year |
| `"keep_past_projects": false` | None |
| `"keep_past_projects": true` | All |

Explicit selections include repositories in a nonempty `include` list or `--include`, entries in `projects`, and selected private projects. Exclusions always win. An exclusion list alone does not pin the remaining repositories.

For example, a project last pushed in December 2026 remains visible in 2027. In 2028 it drops off unless selected or updated. A manually configured end date takes precedence over the last push.

Fixed annual and multi-year periods still hide earlier rows unless you set `keep_past_projects` to `true`. The v1.5.0 action does not apply automatic rollover.

## Timeline periods

GitTimeline v1.5.0 reads the following period settings from `config.json`. Existing configurations with no period or year settings continue to show the current UTC year.

- **Annual** (`"period": "annual"`) is the default. Set `start_year` to display a specific year. The action ignores `end_year`. The configurator omits `start_year` for the current UTC year so the timeline advances each January.
- **Multi-year** (`"period": "multi-year"`) includes both `start_year` and `end_year`. The configurator exports both values. In a hand-written configuration, each missing year defaults to the current UTC year.

  ```json
  {
    "period": "multi-year",
    "start_year": 2023,
    "end_year": 2025
  }
  ```

- **All-time** (`"period": "all-time"`) spans the earliest through the latest year among the selected project dates and the current UTC year. It ignores explicit year settings. With no project dates, it shows the current UTC year.

Years must be integers from 100 to 9998; the start year cannot exceed the end year. Annual ranges use monthly labels; broader ranges use adaptive year labels. By default, projects and release markers outside the selected period are excluded, and Today appears only when the current date is inside the range. The selected range also limits default-branch commit activity queries.

Choose **Period** in the web configurator to preview and export these options. Reload activity details after changing the selected period. For local generation, pass the saved configuration to `python timeline.py YOUR_USERNAME --config config.json`. The [dark](assets/timeline-multi-year-dark.svg) and [light](assets/timeline-multi-year-light.svg) examples use fictional projects and can be regenerated with `python scripts/generate-multi-year-samples.py`.

To upgrade an existing installation, change the GitTimeline step to `uses: gunmin20/git-timeline@v1.5.0` and commit the updated workflow. Keep `config.json` at the root of the repository that runs the workflow.

## Keep earlier projects

The example workflow and default web configurator export use **v1.5.0**, which ignores `keep_past_projects`. To keep every selected project, use **Keep all selected** in the configurator and save both files, or follow these steps.

1. In your workflow, replace only the GitTimeline `uses` line with the following [tested revision](https://github.com/gunmin20/git-timeline/commit/c831b916456a44d34b3fbd0688c787dd80ad3139). Keep the indentation and existing inputs.

   ```yaml
   uses: gunmin20/git-timeline@c831b916456a44d34b3fbd0688c787dd80ad3139
   ```

2. Add this setting to each existing `config.json` used by the workflow. Preserve your repository filters and other settings.

   ```json
   {
     "keep_past_projects": true
   }
   ```

Run the workflow again and check the generated SVG. Earlier projects show their last activity date and an empty bar area. The annual axis still runs from January through December. Excluded projects stay hidden. To use automatic rollover instead, remove the setting entirely. Set it to `false` to preserve the v1.5.0 period filter.

If you export the files again using the stable v1.5.0 workflow, reapply both changes. The stable preview hides earlier rows.

## Profile integration

Paste the Markdown exported by the configurator into your profile README, or adapt this example:

```markdown
![Project Development Timeline](https://raw.githubusercontent.com/YOUR_USERNAME/YOUR_USERNAME/main/timeline.svg) <!-- gittimeline -->
```

Adjust the repository and branch if needed. The configurator stores unchecked public repositories in an exclusion list so newly created eligible repositories appear automatically. Private project preview dates are illustrative. The browser never requests a token and is subject to unauthenticated GitHub API limits.

## Earlier projects in the web configurator

Under **Appearance → Earlier projects**, choose how to handle a project whose last push predates the visible period.

- **In this period only** uses stable v1.5.0. It hides earlier rows.
- **Automatic** keeps the previous calendar year's projects on the current annual chart. In step 1, check **Keep across years** for older public projects you want to retain. Renamed public projects and selected private projects are retained automatically. Fixed periods hide earlier rows.
- **Keep all selected** keeps all earlier selections, including in fixed periods.

Both preview options export a workflow pinned to the development revision with rollover support. Download and commit both files each time you change modes. The automatic mode omits `keep_past_projects` and saves pinned public repositories as entries in `projects`. Clearing a repository selection still excludes it.

Earlier rows show a date instead of a bar. Private dates in the browser are illustrative. The Action uses repository metadata for the actual dates.

## Run locally

Requires Python 3.10+.

```sh
python timeline.py YOUR_USERNAME --output timeline.svg
python timeline.py YOUR_USERNAME --include project-one project-two --theme light
```

Optional: set `GITHUB_TOKEN` in your environment to increase GitHub API limits. Never commit tokens.

All project bars use the same theme-specific blue. Use `--releases` to include published release markers.

## Validate a configuration locally (development version)

From a checkout containing the validation command, run:

```sh
python timeline.py YOUR_USERNAME --config config.json --validate-config
```

This checks the file and any `TIMELINE_PRIVATE_PROJECTS` environment mapping without a token, GitHub requests or SVG writes. A valid configuration exits with code 0. Invalid settings exit with code 2. Repository access, existence and dates supplied by GitHub are checked only during generation.

Generation performs the same checks before contacting GitHub. Unknown options, duplicate JSON keys, blank filter entries and invalid project overrides now stop generation, even for excluded repositories. Remove unused custom keys before upgrading. The optional `$schema` key and legacy project status and color fields are accepted.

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
- `show_private_badge` publicly marks visible private aliases with locks. Private activity history stays excluded.
- `show_archived` shows an archive icon. `highlight_major_releases` uses gold diamonds for stable major tags and adds a visible-period release summary when labels are enabled.
- `show_commit_density` shades weekly public commits. Set `density_style` to `soft`, `balanced` (default), or `strong`. These visualization switches default to false.
- `show_commit_gaps`: boolean, default true.
- `inactivity_days`: minimum gap between observed default-branch commit dates, default 30 (1–366). Hatched intervals are bounded by two commits, not inferred from the last push. Other branches are not inspected.

Private repositories are excluded by default.

## Release markers and automation

Run `python timeline.py YOUR_USERNAME --releases` to fetch published releases and draw diamond markers. Draft releases are excluded. Version labels use thin diagonal lines above or below their markers. Same-day releases and releases whose diamonds overlap (less than 12 SVG units from the newest marker, approximately seven days for an annual view; a longer interval for broader ranges) share a marker. With major highlighting disabled they show the most recently published tag plus the number of additional releases (for example, `v1.1.4 +3`). Arbitrary tag names are supported. At most two label lanes are used per project; recent dates take priority, and all markers retain full tag and date tooltips.

The generated workflow runs daily at 03:17 UTC or on manual dispatch. It commits `timeline.svg` only when the image changes. For automatic cache refresh, install the updated workflow and paste the complete marked image line exactly as exported in the same repository’s root README.md. The next run pins that link to the SVG commit and later changes refresh it in a second commit pushed together with the image. Unmarked links and separate repositories keep their existing URLs. The stable `timeline.svg` remains available. Removing the marker stops automatic link changes. Restore the branch URL if you want an unpinned image.

## Reusable GitHub Action

The [example workflow](../examples/use-gittimeline.example.yml) and the default configurator export both use `gunmin20/git-timeline@v1.5.0`. To install manually, copy the example into the destination repository's `.github/workflows/` directory. The example is named **Generate profile timeline** and defaults to the repository owner.

The [composite action](../action.yml) reads `config.json` when present and creates any missing directories for the output file. Use `contents: read` for generation alone. The commit step requires `contents: write`. The smoke test invokes the local action and checks its SVG output.

## Selected private projects

Optional: create a fine-grained personal access token restricted to the selected repositories with Metadata read access. Store it as the Actions secret TIMELINE_PRIVATE_TOKEN.

Create another Actions secret TIMELINE_PRIVATE_PROJECTS containing a JSON object mapping repository names to public display aliases, for example:

```json
{"private-demo": "Upcoming Project"}
```

The configurator exports the mapping separately and enables the `private-token` and `private-projects` inputs when you select private projects. If using the example workflow, uncomment both inputs.

The configurator provides direct links to token creation and destination repository secrets, plus copy controls for both secret names. If a selected private repository API request fails, GitTimeline skips that entry and prints its selection number and HTTP status without its name or token. Other projects continue to render; inspect warnings because skipped rows disappear from the generated SVG. Invalid configuration and missing tokens still fail generation.

Do not put confidential repository names in a public config file. Locally, the same JSON can be supplied through the environment or the private_projects config field. Include/exclude filters still apply.

### Select private projects by alias

**Development version only.** The v1.5.0 action accepts aliases in `exclude` but ignores them in `include` and `--include`. On v1.5.0, leave the allowlist empty and use exclusions if you need to keep private names out of public files.

With the development version and the secret mapping above, you can select a public repository and a private alias in `config.json`:

```json
{"include": ["demo", "Upcoming Project"]}
```

The CLI equivalent is `--include demo "Upcoming Project"`. When both filters are present, a project must match both. Matching ignores case. Exclusions take priority, and existing repository-name filters still work.

Give each private project a unique alias that differs from repository names. A conflicting alias triggers a warning when selected. Repository names take priority, and a shared alias alone selects none of the private projects.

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

The SVG includes a UTC Today marker when the current date is visible, monthly or yearly labels depending on the selected period, and tooltips for exact dates. The browser CI checks text bounds in Chromium and uploads a screenshot for visual review.

### Local Chromium checks

With Node.js installed, run these commands from the repository root:

```sh
npm install --no-save playwright yaml
npx playwright install chromium
node scripts/test-svg-render.mjs timeline.svg
node scripts/test-configurator.mjs
```

## License

GitTimeline is open-source software released under the [MIT License](../LICENSE).

Copyright © 2026 gunmin20.

### Permissions

The MIT License permits you to:

- Use GitTimeline for personal, educational, and commercial purposes.
- Copy, modify, merge, publish, and redistribute the software.
- Incorporate the software into open-source or proprietary projects.
- Sublicense or sell copies of the software.

### Conditions

Include the original copyright notice and MIT permission notice in all copies or substantial portions of the software. Modified versions are not required to be published or licensed under the MIT License, provided the original notices are preserved where required.

### Generated timelines

You may use generated SVG timelines in GitHub profiles, portfolios, documentation, and commercial projects. Using a generated timeline does not by itself require you to open-source your project. Repository names, third-party content, and other data displayed in a timeline may be subject to separate rights or restrictions.

### Warranty and liability

GitTimeline is provided "as is", without warranties of any kind, express or implied, including merchantability, fitness for a particular purpose, and noninfringement. The authors and copyright holders disclaim liability as stated in the license.

This section is an explanatory summary. The full [MIT License](../LICENSE) is the authoritative license text.
