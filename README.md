<div align="center">

<img src="docs/assets/logo.svg" width="120" alt="GitTimeline logo">

# GitTimeline

**Your projects. Your progress. One timeline.**

Show project lifetimes, weekly commits and releases on your GitHub profile with one SVG that updates daily.

[![Stars](https://img.shields.io/github/stars/gunmin20/git-timeline?style=flat-square&logo=github)](https://github.com/gunmin20/git-timeline/stargazers)
[![Release](https://img.shields.io/github/v/release/gunmin20/git-timeline?style=flat-square)](https://github.com/gunmin20/git-timeline/releases/latest)
[![License](https://img.shields.io/badge/license-MIT-blue?style=flat-square)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white)](docs/guide.md#run-locally)

**English** · [한국어](docs/README.ko.md)

[![Get started](https://img.shields.io/badge/Get%20started-238636?style=for-the-badge)](https://gunmin20.github.io/git-timeline/)
<a href="docs/guide.md"><img alt="Documentation" src="https://img.shields.io/badge/Documentation-30363D?style=for-the-badge"></a>
<a href="https://github.com/gunmin20/git-timeline/issues"><img alt="Report an issue" src="https://img.shields.io/badge/Report%20an%20issue-30363D?style=for-the-badge&logo=github"></a>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/timeline-dark.svg?v=15">
  <source media="(prefers-color-scheme: light)" srcset="docs/assets/timeline-light.svg?v=15">
  <img src="docs/assets/timeline-dark.svg?v=15" width="820" alt="Orbit Engine releases, a private prototype and a break in Pixel Atlas activity">
</picture>

<sub>Fictional projects with optional activity and release settings enabled.</sub>

</div>

## Quick start

You can set up a public timeline in your browser without a fork, a local Python installation or a personal access token.

1. Open or create your public profile repository. If your username is `alice`, use `alice/alice`.
2. Open the [web configurator](https://gunmin20.github.io/git-timeline/), enter your username and choose **Load public repositories**. Select projects and choose a period and theme.
3. Select **Load activity details** to preview public releases and commit activity. Use **Download workflow YAML**, **Download config.json** and **Copy profile Markdown**.
4. Commit the following files to `main` in your profile repository.

   | File | What to put there |
   | --- | --- |
   | `README.md` | Paste the entire Markdown image line where you want the chart. Keep the trailing `<!-- gittimeline -->` comment on that line. |
   | `config.json` | Save the downloaded configuration at the repository root. |
   | `.github/workflows/gittimeline.yml` | Save the downloaded workflow here. |

5. Open **Actions → Update GitTimeline → Run workflow**. When it finishes, check your profile. The workflow also runs daily at 03:17 UTC.

For private projects, [configure both Actions secrets](docs/guide.md#selected-private-projects) before the first run. Keep the private selection JSON out of public files.

## Upgrading to [v1.5.0](https://github.com/gunmin20/git-timeline/releases/tag/v1.5.0)

Change the action reference to `gunmin20/git-timeline@v1.5.0`. Existing configurations work as they are. For automatic image URL updates, also copy the commit step from the [example workflow](examples/use-gittimeline.example.yml) and replace the old image line with the one from the configurator. Preserve any custom inputs and secrets.

**Testing the next release?** [Use the candidate workflow](docs/guide.md#keep-earlier-projects) and keep a copy of your current configuration. The annual chart now retains recent and selected projects by default. Set `keep_past_projects` to `false` for the old behavior. [Check your configuration locally](docs/guide.md#validate-a-configuration-locally-development-version) before upgrading.

## Reading the timeline

The default view includes non-empty public repositories you own, excluding forks. Each bar spans repository creation to the latest push. A solid bar can include weeks without commits.

| Chart element | Meaning |
| --- | --- |
| Left-pointing tip | The project started before the displayed period. Hatching continues into the tip if a measured gap crosses that boundary. |
| Diagonal stripes | Two observed default-branch commit dates are at least 30 days apart by default. Change `inactivity_days` to adjust the threshold. |
| Blue intensity | Public default-branch commits per UTC week, Monday through Sunday. The five bands are 1–5, 6–15, 16–30, 31–50 and 51+. Empty weeks use minimum intensity. |
| Hollow and gold diamonds | With major highlighting enabled, gold marks stable major tags such as `v2.0.0`. Other releases use hollow diamonds. Nearby releases can share a marker. |
| Version below a name | With major highlighting and version labels enabled, this shows the latest visible tag and the number of releases in the period. Thin lines connect labels to markers. |
| Lock and archive box | The lock marks a private alias. The box marks an archived project. A project can have both. |

For example, Orbit Engine has four releases but only three labels on the bar. The July release, `v1.3.0`, has a hollow diamond. Its tag is omitted to make room for the latest version and major milestones.

## Activity visualization

To match the example, merge these options into your existing `config.json`. Keep your project selection and date settings. All four switches are off by default.

```json
{
  "show_commit_density": true,
  "density_style": "balanced",
  "highlight_major_releases": true,
  "show_archived": true,
  "show_private_badge": true
}
```

Choose `soft` (45–100%), `balanced` (30–100%) or `strong` (15–100%) for `density_style`. Gap hatching is independent of density.

**Privacy** — Turning on `show_private_badge` reveals which aliases are private. Selected private projects expose their aliases and dates even with the lock hidden. GitTimeline skips their commit and release histories.

## Timeline periods

> **Preview feature** — v1.5.0 ignores `keep_past_projects`. To keep earlier rows on the annual chart, [use the pinned preview and enable the option](docs/guide.md#keep-earlier-projects).

**Annual** defaults to the current UTC year. Choose a specific year or select **Multi-year** to include both start and end years. **All-time** spans the selected projects and always includes the current UTC year.

<picture>
  <source media="(prefers-color-scheme: light)" srcset="docs/assets/timeline-multi-year-light.svg">
  <img src="docs/assets/timeline-multi-year-dark.svg" width="820" alt="Multi-year timeline from 2023 to 2025">
</picture>

[Period settings](docs/guide.md#timeline-periods)

## Themes

Display the same project data in dark or light mode.

| Dark theme | Light theme |
| --- | --- |
| ![Dark theme](docs/assets/timeline-dark.svg?v=15) | ![Light theme](docs/assets/timeline-light.svg?v=15) |

## Web configurator

Customize your timeline and preview the result directly in your browser.

[![Web configurator screenshot](docs/assets/configurator-example.png)](https://gunmin20.github.io/git-timeline/)

## Showcase

GitTimeline in use on [gunmin20's GitHub profile](https://github.com/gunmin20).

[![GitHub profile integration](docs/assets/profile.png)](https://github.com/gunmin20)

## Run locally

Use Python 3.10 or later. The renderer uses the standard library.

```bash
git clone --branch v1.5.0 https://github.com/gunmin20/git-timeline.git
cd git-timeline
python timeline.py YOUR_USERNAME --output timeline.svg --releases
```

## Documentation

- [Profile integration](docs/guide.md#profile-integration)
- [Configuration options](docs/guide.md#configuration)
- [Release markers and automation](docs/guide.md#release-markers-and-automation)
- [Reusable GitHub Action](docs/guide.md#reusable-github-action)
- [Selected private projects and security](docs/guide.md#selected-private-projects)
- [Manual project dates](docs/guide.md#manual-project-dates)
- [Development and tests](docs/guide.md#tests)

## FAQ

**Why is the old image still visible?**

Check the latest Actions run and open `timeline.svg` in the repository. If the file is current, check that the exported line in the root README still includes `<!-- gittimeline -->`. The workflow updates that line to point to the SVG commit. Unmarked lines and links in other repositories keep their branch URLs.

**Why are releases or gradients missing in the preview?**

Select **Load activity details** after changing the period. The preview uses sample dates for private projects. Public data requests are subject to GitHub API limits.

**Why did the workflow fail to save the image?**

Check that Actions is enabled and the workflow has `contents: write` permission.

## Contributing

See the [contribution guide](CONTRIBUTING.md) for local tests, [bug reports and feature requests](https://github.com/gunmin20/git-timeline/issues/new/choose), and pull requests. Read the [security policy](SECURITY.md) before reporting sensitive issues. See the [changelog](CHANGELOG.md) for published changes.

## License

GitTimeline is free and open-source software released under the [MIT License](LICENSE).

You are free to:

- Use GitTimeline for personal and commercial projects.
- Copy, modify, and integrate it into your own projects.
- Publish, distribute, sublicense, or sell copies of the software.

The original copyright and license notice must be included in all copies or substantial portions of the software. The software is provided **as is**, without warranty, and the authors and copyright holders are not liable for claims, damages, or other liability arising from its use.

Copyright © 2026 gunmin20.

See the [full MIT License](LICENSE) for the legally applicable terms.
