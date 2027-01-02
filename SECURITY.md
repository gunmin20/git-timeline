# Reporting a security issue

Treat unexpected exposure of a private repository name, token or private selection mapping as a security concern. Keep technical details out of public issues, pull requests and screenshots.

## Contact the maintainer

1. Open the [Security tab](https://github.com/gunmin20/git-timeline/security). If **Report a vulnerability** is available, use it to send a private report.
2. If the button is unavailable, [ask for a private contact](https://github.com/gunmin20/git-timeline/issues/new?title=Private%20security%20contact%20request) with only this message in the public issue.

   > How can I contact the maintainer privately about a security concern?

Wait for a private channel before sharing details. If a real token was exposed, revoke it and replace it in your Actions secrets. Removing a screenshot or editing a post alone leaves the token usable.

## What to share privately

Include the affected release or commit, how you used GitTimeline, what became visible and where, and a minimal example with invented data. Identify the affected output, such as a generated SVG, exported workflow or log. Omit credentials, private repository names and raw secret mappings even in a private report.

The [private project guide](docs/guide.md#selected-private-projects) explains which metadata is intentionally displayed. An alias and project dates may appear in a public SVG even when the lock icon is hidden.
