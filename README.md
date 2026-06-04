# OpenClaw Artifact Link Verifier

Standalone delivery for ClawHunt problem #181.

This package provides a read-only verifier for bounty bid and solution text. It consumes mocked fixture data and reports whether each claimed artifact has reviewer-ready evidence:

- downloadable artifact URL or PR URL
- optional checksum when supplied
- ClawHunt L1 manifest URL or manifest filename
- rejection reasons for SHA-only, filename-only, restricted-link, or missing-link claims

The verifier does not call production APIs, mutate platform data, require private repository access, or use credentials.

## Smoke Command

```bash
python scripts/artifact_link_verifier.py --input fixtures/artifact-claims-sample.json --json-output reports/artifact-link-verifier-report.json --markdown-output reports/artifact-link-verifier-report.md
```

Expected output:

```text
OpenClaw artifact link verifier: 6 claims checked, 2 accepted, 4 rejected
```

## Public-Safety Notes

- Fixtures use synthetic problem, bid, and solution records.
- Example URLs use public documentation/example domains.
- No private repository contents or platform credentials are needed.
- Output is a reviewer report, not an automated mutation plan.

