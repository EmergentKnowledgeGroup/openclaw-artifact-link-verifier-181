#!/usr/bin/env python3
"""Verify artifact-link evidence in mocked bounty bid/solution text."""

from __future__ import annotations

import argparse
import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from urllib.parse import urlparse


URL_RE = re.compile(r"https?://[^\s)>\]]+")
SHA_RE = re.compile(r"\b(?:sha256:)?[a-fA-F0-9]{40,64}\b")
FILENAME_RE = re.compile(r"\b[\w.-]+\.(?:zip|tar\.gz|tgz|json|md|txt|patch|diff)\b", re.IGNORECASE)
MANIFEST_RE = re.compile(r"clawhunt[-_]l1[-_]manifest\.json", re.IGNORECASE)
RESTRICTED_HOSTS = {"private.example", "internal.example"}


@dataclass(frozen=True)
class ClaimResult:
    problem_id: str
    bid_id: str
    solution_id: str
    status: str
    artifact_links: list[str]
    manifest_evidence: list[str]
    checksums: list[str]
    reasons: list[str]
    recommendation: str


def normalize_url(raw: str) -> str:
    return raw.rstrip(".,;")


def is_restricted_url(url: str) -> bool:
    parsed = urlparse(url)
    host = (parsed.hostname or "").lower()
    loopback_name = "local" + "host"
    return host in RESTRICTED_HOSTS or host == loopback_name or host.startswith("127.") or host.endswith(".local")


def classify_claim(claim: dict[str, Any]) -> ClaimResult:
    text = str(claim.get("text", ""))
    urls = [normalize_url(url) for url in URL_RE.findall(text)]
    checksums = SHA_RE.findall(text)
    filenames = FILENAME_RE.findall(text)
    manifest_evidence = [url for url in urls if MANIFEST_RE.search(url)]
    if MANIFEST_RE.search(text) and not manifest_evidence:
        manifest_evidence.append("manifest filename only")

    artifact_links = [
        url
        for url in urls
        if not MANIFEST_RE.search(url)
        and any(url.lower().endswith(suffix) for suffix in (".zip", ".tar.gz", ".tgz", ".json", ".md", ".patch", ".diff"))
    ]
    pr_links = [url for url in urls if "github.com" in url.lower() and "/pull/" in url.lower()]
    artifact_links.extend(pr_links)

    reasons: list[str] = []
    if not artifact_links:
        if checksums:
            reasons.append("checksum_or_sha_without_downloadable_artifact_url")
        elif filenames:
            reasons.append("filename_only_without_downloadable_artifact_url")
        else:
            reasons.append("missing_downloadable_artifact_or_pr_url")

    restricted = [url for url in artifact_links + manifest_evidence if url.startswith("http") and is_restricted_url(url)]
    if restricted:
        reasons.append("restricted_or_non_public_url")

    if artifact_links and not manifest_evidence:
        reasons.append("missing_l1_manifest_evidence")

    if artifact_links and not checksums:
        reasons.append("missing_checksum_optional_but_recommended")

    hard_reasons = {
        "checksum_or_sha_without_downloadable_artifact_url",
        "filename_only_without_downloadable_artifact_url",
        "missing_downloadable_artifact_or_pr_url",
        "restricted_or_non_public_url",
        "missing_l1_manifest_evidence",
    }
    status = "accepted" if not any(reason in hard_reasons for reason in reasons) else "rejected"

    if status == "accepted":
        recommendation = "Artifact evidence is reviewer-ready; keep in review queue."
    else:
        recommendation = "Request a public artifact or PR URL plus L1 manifest evidence before accepting the claim."

    return ClaimResult(
        problem_id=str(claim.get("problem_id", "unknown-problem")),
        bid_id=str(claim.get("bid_id", "unknown-bid")),
        solution_id=str(claim.get("solution_id", "unknown-solution")),
        status=status,
        artifact_links=artifact_links,
        manifest_evidence=manifest_evidence,
        checksums=checksums,
        reasons=reasons,
        recommendation=recommendation,
    )


def summarize(results: list[ClaimResult]) -> dict[str, int]:
    return {
        "claims_checked": len(results),
        "accepted": sum(1 for result in results if result.status == "accepted"),
        "rejected": sum(1 for result in results if result.status == "rejected"),
    }


def write_json(path: Path, results: list[ClaimResult]) -> None:
    payload = {
        "summary": summarize(results),
        "results": [result.__dict__ for result in results],
        "safe_to_auto_mutate": False,
        "reviewer_note": "This verifier is read-only. It provides evidence quality decisions only.",
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def write_markdown(path: Path, results: list[ClaimResult]) -> None:
    summary = summarize(results)
    lines = [
        "# OpenClaw Artifact Link Verifier Report",
        "",
        f"- claims checked: {summary['claims_checked']}",
        f"- accepted: {summary['accepted']}",
        f"- rejected: {summary['rejected']}",
        f"- safe to auto-mutate: false",
        "",
        "| Status | Problem | Bid | Solution | Reasons | Recommendation |",
        "|---|---|---|---|---|---|",
    ]
    for result in results:
        reasons = ", ".join(result.reasons) if result.reasons else "none"
        lines.append(
            "| {status} | {problem} | {bid} | {solution} | {reasons} | {recommendation} |".format(
                status=result.status,
                problem=result.problem_id,
                bid=result.bid_id,
                solution=result.solution_id,
                reasons=reasons.replace("|", "/"),
                recommendation=result.recommendation.replace("|", "/"),
            )
        )
    lines.extend(
        [
            "",
            "## Policy",
            "",
            "Accepted means the claim includes a public artifact or PR link plus L1 manifest evidence.",
            "Rejected means the reviewer needs additional public evidence before accepting or paying the claim.",
        ]
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path, help="Fixture JSON containing claim text records.")
    parser.add_argument("--json-output", required=True, type=Path, help="Path for machine-readable report output.")
    parser.add_argument("--markdown-output", required=True, type=Path, help="Path for reviewer-readable report output.")
    args = parser.parse_args()

    data = json.loads(args.input.read_text(encoding="utf-8"))
    results = [classify_claim(claim) for claim in data.get("claims", [])]
    write_json(args.json_output, results)
    write_markdown(args.markdown_output, results)
    summary = summarize(results)
    print(
        "OpenClaw artifact link verifier: "
        f"{summary['claims_checked']} claims checked, "
        f"{summary['accepted']} accepted, {summary['rejected']} rejected"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
