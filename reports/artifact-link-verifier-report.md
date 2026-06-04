# OpenClaw Artifact Link Verifier Report

- claims checked: 6
- accepted: 2
- rejected: 4
- safe to auto-mutate: false

| Status | Problem | Bid | Solution | Reasons | Recommendation |
|---|---|---|---|---|---|
| accepted | P-201 | B-201-A | S-201-A | none | Artifact evidence is reviewer-ready; keep in review queue. |
| rejected | P-202 | B-202-A | S-202-A | checksum_or_sha_without_downloadable_artifact_url | Request a public artifact or PR URL plus L1 manifest evidence before accepting the claim. |
| rejected | P-203 | B-203-A | S-203-A | filename_only_without_downloadable_artifact_url | Request a public artifact or PR URL plus L1 manifest evidence before accepting the claim. |
| accepted | P-204 | B-204-A | S-204-A | missing_checksum_optional_but_recommended | Artifact evidence is reviewer-ready; keep in review queue. |
| rejected | P-205 | B-205-A | S-205-A | restricted_or_non_public_url, missing_checksum_optional_but_recommended | Request a public artifact or PR URL plus L1 manifest evidence before accepting the claim. |
| rejected | P-206 | B-206-A | S-206-A | missing_downloadable_artifact_or_pr_url | Request a public artifact or PR URL plus L1 manifest evidence before accepting the claim. |

## Policy

Accepted means the claim includes a public artifact or PR link plus L1 manifest evidence.
Rejected means the reviewer needs additional public evidence before accepting or paying the claim.
