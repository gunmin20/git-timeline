# Contributing to GitTimeline

English and Korean reports are welcome. 한국어로도 이슈와 PR을 작성할 수 있습니다.

- [Report a bug](https://github.com/gunmin20/git-timeline/issues/new?template=bug_report.yml) with a small, fictional example.
- [Suggest a feature](https://github.com/gunmin20/git-timeline/issues/new?template=feature_request.yml) by describing the profile you want to build.
- For suspected data leaks or vulnerabilities, follow the [security policy](SECURITY.md) before sharing details.

## Start with a local example

Fork the repository, clone your fork, then run these commands from its root with Python 3.10 or later and Git installed. The Python suite uses the standard library and runs without a GitHub token.

```sh
git switch -c fix/annual-labels
python -m unittest discover -v
```

To inspect the renderer without querying GitHub, save the following as a temporary Python file in the repository root and run it there.

```python
from datetime import date
from pathlib import Path
from timeline import render

projects = [
    dict(name="Example", start=date(2025, 12, 20), end=date(2026, 2, 8)),
    dict(name="Prototype", private=True, start=date(2026, 1, 1), end=date(2026, 3, 1)),
]
for theme in ("light", "dark"):
    svg = render(projects, theme, bounds=(date(2026, 1, 1), date(2027, 1, 1)),
                 show_private_badge=True)
    Path(f"preview-{theme}.svg").write_text(svg, encoding="utf-8")
```

Open both SVGs in a browser. Check that Example continues from the previous year and Prototype has a lock. Keep temporary files out of your commit.

## Choose checks for your change

| Area | What to check |
| --- | --- |
| Python renderer | Add a regression test with fixed dates. Check January boundaries and both themes. |
| Web configurator | Compare the preview with the Python SVG. Check the exported JSON and workflow using the [browser tests](.github/workflows/svg-browser-render.yml). |
| Action or workflow | Check [action inputs](action.yml), the [example workflow](examples/use-gittimeline.example.yml) and configurator exports together. |
| Documentation | Check relative links and keep the [English](README.md) and [Korean](docs/README.ko.md) setup instructions consistent. Distinguish released features from development work. |

For private-project cases, mock the API and check the exported SVG, public config and logs for unintended names. Use invented names throughout.

## Send a pull request

Open a focused PR against `main`. Describe the user-visible change and include the commands you ran. Mention checks you skipped and why. For visual changes, attach light and dark examples using fictional data. Explain any change to existing configurations or defaults. Small independent commits make review easier.

See the [guide](docs/guide.md), [release history](CHANGELOG.md) and [MIT license](LICENSE).
