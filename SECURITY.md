# Security policy

## Supported versions

Only the live case study page and the latest release get security fixes.

| Version | Supported |
| --- | --- |
| 1.x (latest) | Yes |
| Older | No |

## Reporting a vulnerability

Please report security problems privately, not in a public issue.

1. Go to the repository's **Security** tab and choose **Report a vulnerability**. This opens a private advisory that only the maintainer can see.
2. Describe the problem, the affected page or file, and how to reproduce it.

You should get a reply within 7 days. Once a fix is released, the advisory is published with credit to you, unless you'd rather stay anonymous.

## Scope

These are in scope:

- The case study page at https://zakjrademacher.github.io/false-edges/, including script injection.
- The code that downloads and checks the data, runs the research and builds the page.
- Secrets or private data committed to the repository, the GitHub Actions workflows, and pinned dependencies.

Out of scope are problems in the providers' data, the providers' services and GitHub itself, and disagreements about the analysis (open an issue for those).
