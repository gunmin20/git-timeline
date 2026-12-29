<div align="center">

<img src="docs/assets/logo.svg" width="120" alt="GitTimeline logo">

# GitTimeline

**Your projects. Your progress. One timeline.**

Visualize your GitHub development history with customizable, self-updating SVG timelines.

[![Stars](https://img.shields.io/github/stars/gunmin20/git-timeline?style=flat-square&logo=github)](https://github.com/gunmin20/git-timeline/stargazers)
[![Release](https://img.shields.io/github/v/release/gunmin20/git-timeline?style=flat-square)](https://github.com/gunmin20/git-timeline/releases/latest)
[![License](https://img.shields.io/badge/license-MIT-blue?style=flat-square)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white)](docs/guide.md#run-locally)

**English** · [한국어](docs/README.ko.md)

[![Get started](https://img.shields.io/badge/Get%20started-238636?style=for-the-badge)](https://gunmin20.github.io/git-timeline/)
<a href="docs/guide.md"><img alt="Documentation" src="https://img.shields.io/badge/Documentation-30363D?style=for-the-badge"></a>
<a href="https://github.com/gunmin20/git-timeline/issues"><img alt="Report an issue" src="https://img.shields.io/badge/Report%20an%20issue-30363D?style=for-the-badge&logo=github"></a>

<br>

<img src="docs/assets/timeline-dark.svg?v=15" alt="Example GitTimeline showing project development periods and release markers" width="820">

<sub>Example SVG timeline with fictional project data.</sub>

</div>

## What is GitTimeline?

GitHub contribution graphs show when you contributed. GitTimeline shows each project's history from repository creation to the latest push, with release milestones and optional activity gaps.

It generates standalone SVG images for GitHub profiles, portfolio websites and project documentation. No external Python packages or hosted image service are required.

## Features

| Feature | Description |
| --- | --- |
| Project timelines | Show one year, a range of years or the full project history. |
| Release milestones | Display published release tags as diamond markers. |
| Activity gaps | Highlight gaps between observed default-branch commits. |
| Customization | Select projects, rename them, override dates and choose light or dark themes. |
| Private projects | Optionally display selected private projects using public aliases. |
| Automatic updates | Regenerate the SVG daily through GitHub Actions. |
| Web configurator | Preview and export setup files without installing Python locally. |

## Themes

Display the same project data in dark or light mode.

| Dark theme | Light theme |
| --- | --- |
| ![Dark theme](docs/assets/timeline-dark.svg?v=15) | ![Light theme](docs/assets/timeline-light.svg?v=15) |

## Timeline periods

GitTimeline v1.5.0 supports three options under **Period**. **Annual** shows the current UTC year by default or a year you choose. **Multi-year** includes both the start and end years. **All-time** covers the selected projects' dates and always includes the current UTC year.

![Multi-year timeline with fictional projects](docs/assets/timeline-multi-year-dark.svg)

[Light theme sample](docs/assets/timeline-multi-year-light.svg) · [Period configuration](docs/guide.md#timeline-periods)

The example above uses fictional projects. The exported workflow uses `gunmin20/git-timeline@v1.5.0` and reads the selected period from `config.json`. Existing configurations without period or year settings still show the current UTC year.

## Activity visualization

A continuation triangle inherits hatching when a measured commit gap spans the left boundary. The following optional `config.json` settings default to `false`. In the configurator, use **Load activity details** to preview public activity.

- Enable **Show weekly commit density** with `show_commit_density`. Set `density_style` to `soft` (45–100%), `balanced` (default, 30–100%) or `strong` (15–100%). The gradient uses public default-branch totals for visible Monday–Sunday dates in UTC (1–5, 6–15, 16–30, 31–50, 51+). Empty weeks use minimum intensity. Gap hatching is independent. Private history is never fetched.
- `show_private_badge` adds a lock and a Private legend entry for visible private rows. Off by default. Enabling it makes the private status public while keeping the repository name behind its alias.
- `show_archived` adds a box icon beside archived projects.
- `highlight_major_releases` marks stable releases such as v2.0.0 or 2.0.0 with a larger gold diamond when release markers are enabled.

## Web configurator

Customize your timeline and preview the result directly in your browser.

[![Web configurator screenshot](docs/assets/configurator-example.png)](https://gunmin20.github.io/git-timeline/)

## Showcase

GitTimeline in use on [gunmin20's GitHub profile](https://github.com/gunmin20).

[![GitHub profile integration](docs/assets/profile.png)](https://github.com/gunmin20)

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

Keep the exported image line and its `<!-- gittimeline -->` comment together. In the same repository, the next workflow run updates the marked link to the commit containing the latest SVG. A separate image repository keeps the branch URL.

Your timeline will then update automatically each day. You do not need to fork this repository or create a personal access token for public repositories.

> If the workflow cannot commit the SVG, check that GitHub Actions is enabled and the workflow has `contents: write` permission. If you use a separate public SVG repository, upload the configuration and workflow there instead.

## How it works

```text
GitHub API → GitTimeline (Python) → SVG → Profile README
                   ↑
          GitHub Actions / config.json
```

The default annual view includes non-empty public repositories that are not forks. Bars represent repository lifetime, not uninterrupted development. See the [timeline guide](docs/guide.md#how-the-timeline-works) for date and visibility rules.

## Other ways to use GitTimeline

**Run locally** (Python 3.10+):

```bash
git clone https://github.com/gunmin20/git-timeline.git
cd git-timeline
python timeline.py YOUR_USERNAME --output timeline.svg --releases
```

**GitHub Action:** use `gunmin20/git-timeline@v1.5.0` with the [example workflow](examples/use-gittimeline.example.yml).

## Documentation

- [Profile integration](docs/guide.md#profile-integration)
- [Configuration options](docs/guide.md#configuration)
- [Release markers and automation](docs/guide.md#release-markers-and-automation)
- [Reusable GitHub Action](docs/guide.md#reusable-github-action)
- [Selected private projects and security](docs/guide.md#selected-private-projects)
- [Manual project dates](docs/guide.md#manual-project-dates)
- [Development and tests](docs/guide.md#tests)

## FAQ

**Do I need to fork this repository?** No. The configurator exports the files for your own repository.

**Do I need a personal access token?** Not for the standard public-repository workflow. Selected private projects require additional credentials.

**Does the timeline update automatically?** Yes, the generated workflow runs daily and can also be triggered manually.

**Is private project information visible?** The public SVG exposes selected aliases and dates. Never publish confidential metadata. Read the [private project guide](docs/guide.md#selected-private-projects) before enabling this option.

## Contributing

Bug reports, feature suggestions and pull requests are welcome. Use [GitHub Issues](https://github.com/gunmin20/git-timeline/issues) to share feedback, or submit a [pull request](https://github.com/gunmin20/git-timeline/pulls). Run the [tests](docs/guide.md#tests) before submitting code changes.

## License

GitTimeline is free and open-source software released under the [MIT License](LICENSE).

You are free to:

- Use GitTimeline for personal and commercial projects.
- Copy, modify, and integrate it into your own projects.
- Publish, distribute, sublicense, or sell copies of the software.

The original copyright and license notice must be included in all copies or substantial portions of the software. The software is provided **as is**, without warranty, and the authors and copyright holders are not liable for claims, damages, or other liability arising from its use.

Copyright © 2026 gunmin20.

See the [full MIT License](LICENSE) for the legally applicable terms.

