# Security Policy

## Supported versions

Only the latest release of `enterprise-ai-compliance-rag` on the `main` branch receives security fixes.

## Reporting a vulnerability

**Do not open a public issue for security problems.**

Report privately through GitHub's
[private vulnerability reporting](https://github.com/SaadShafi/enterprise-ai-compliance-rag/security/advisories/new)
("Security" tab, then "Report a vulnerability").

Please include the affected component, steps to reproduce and the impact you expect.
You will get an acknowledgement within 5 working days and a status update within 14 days.
Fixed issues are disclosed in a GitHub Security Advisory with credit to the reporter,
unless you ask to stay anonymous.

## Scope and baseline

The security baseline for every Enterprise AI Lab project is described in
[`docs/security/threat-model.md`](docs/security/threat-model.md) where present, and in the
[Enterprise AI Lab engineering standards](https://github.com/SaadShafi/enterprise-ai-lab/blob/main/docs/standards.md).

This project uses only public or synthetic datasets. Never commit real customer data,
credentials or tokens.
