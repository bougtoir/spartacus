#!/usr/bin/env python3
"""Standalone deterministic validator for SPARTACUS public institutional evidence files.

Scope:
  - Performs structural, schema, referential-integrity, and semantic-guardrail checks
    on data/comparative_institutional_evidence.csv and data/source_manifest.csv.
  - Uses Python 3 standard library only; path-independent (resolves relative to --data-dir
    or the repository root containing this script).
  - Does NOT verify confidential manuscript files or unavailable private raw archives.
"""

from __future__ import annotations

import argparse
import csv
import os
import re
import sys
from pathlib import Path
from typing import Dict, List, Tuple

ALLOWED_EVIDENCE_STATUS = {
    "observed_statutory",
    "observed_empirical",
    "observed_statutory_and_empirical",
    "observed_contextual_non_equivalent",
    "proposed_untested",
}

ALLOWED_ACCESS_LEVEL = {
    "full_text_verified",
    "official_web_page_verified",
    "abstract_and_metadata_verified",
}

ALLOWED_SOURCE_SCOPE = {
    "official_government_or_igo",
    "peer_reviewed_empirical",
    "normative_or_theoretical",
    "historical_or_contextual",
}

REQUIRED_SOURCE_COLS = [
    "source_id",
    "citation_key",
    "authors",
    "year",
    "title",
    "venue_or_publisher",
    "official_url_or_doi",
    "source_scope",
    "access_level",
    "retrieval_utc",
    "public_sha256",
    "public_bytes",
    "retrieval_limitations",
]

REQUIRED_EVIDENCE_COLS = [
    "case_id",
    "case_or_institution",
    "evidence_status",
    "jurisdiction",
    "date_or_effective_period",
    "source_ids",
    "target_population",
    "employer_dependence_de_jure_vs_de_facto",
    "credential_portability",
    "opportunity_progression_and_caps",
    "provider_evaluation_and_accountability",
    "uncertainty_and_limits",
]

FORBIDDEN_PHRASES = [
    "skill-portability, accountability",
    "/home/",
    "/users/",
    "c:\\",
]

ISO_UTC_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
URL_RE = re.compile(r"^https?://\S+$")


def _read_csv_strict(path: Path, expected_cols: List[str], label: str) -> Tuple[List[Dict[str, str]], List[str]]:
    errors: List[str] = []
    if not path.is_file():
        return [], [f"[{label}] Missing required file: {path}"]
    with path.open("r", encoding="utf-8", newline="") as fh:
        raw_rows = list(csv.reader(fh))
    if not raw_rows:
        return [], [f"[{label}] CSV file is empty: {path}"]
    header = raw_rows[0]
    if header != expected_cols:
        errors.append(f"[{label}] Header mismatch: got {header}, expected {expected_cols}")
        return [], errors
    records: List[Dict[str, str]] = []
    for idx, row in enumerate(raw_rows[1:], start=2):
        if len(row) != len(expected_cols):
            errors.append(
                f"[{label}] Malformed row {idx}: expected {len(expected_cols)} columns, got {len(row)}"
            )
            continue
        records.append(dict(zip(expected_cols, row)))
    return records, errors


def validate_public_evidence(data_dir: Path) -> Tuple[bool, Dict[str, int], List[str]]:
    errors: List[str] = []
    src_path = data_dir / "source_manifest.csv"
    ev_path = data_dir / "comparative_institutional_evidence.csv"

    sources, src_errs = _read_csv_strict(src_path, REQUIRED_SOURCE_COLS, "source_manifest")
    evidence, ev_errs = _read_csv_strict(ev_path, REQUIRED_EVIDENCE_COLS, "comparative_evidence")
    errors.extend(src_errs)
    errors.extend(ev_errs)

    source_ids: Dict[str, Dict[str, str]] = {}
    for idx, row in enumerate(sources, start=2):
        sid = row["source_id"].strip()
        if not sid:
            errors.append(f"[source_manifest] Row {idx}: empty source_id")
            continue
        if sid in source_ids:
            errors.append(f"[source_manifest] Row {idx}: duplicate source_id '{sid}'")
        source_ids[sid] = row

        for req in ("citation_key", "authors", "year", "title", "official_url_or_doi", "retrieval_limitations"):
            if not row[req].strip():
                errors.append(f"[source_manifest] Row {idx} ({sid}): empty required field '{req}'")

        if row["source_scope"].strip() not in ALLOWED_SOURCE_SCOPE:
            errors.append(
                f"[source_manifest] Row {idx} ({sid}): invalid source_scope '{row['source_scope']}'"
            )
        if row["access_level"].strip() not in ALLOWED_ACCESS_LEVEL:
            errors.append(
                f"[source_manifest] Row {idx} ({sid}): invalid access_level '{row['access_level']}'"
            )
        if row["official_url_or_doi"].strip() and not URL_RE.match(row["official_url_or_doi"].strip()):
            errors.append(
                f"[source_manifest] Row {idx} ({sid}): invalid official_url_or_doi '{row['official_url_or_doi']}'"
            )
        utc = row["retrieval_utc"].strip()
        if utc and not ISO_UTC_RE.match(utc):
            errors.append(f"[source_manifest] Row {idx} ({sid}): invalid ISO-8601 UTC '{utc}'")
        sha = row["public_sha256"].strip()
        if sha and not SHA256_RE.match(sha):
            errors.append(f"[source_manifest] Row {idx} ({sid}): invalid SHA-256 '{sha}'")
        pbytes = row["public_bytes"].strip()
        if pbytes:
            if not pbytes.isdigit() or int(pbytes) <= 0:
                errors.append(f"[source_manifest] Row {idx} ({sid}): invalid public_bytes '{pbytes}'")
        if bool(sha) != bool(pbytes):
            errors.append(
                f"[source_manifest] Row {idx} ({sid}): public_sha256 and public_bytes must both be populated or both empty"
            )

        joined = " ".join(row.values()).lower()
        for phrase in FORBIDDEN_PHRASES:
            if phrase in joined:
                errors.append(f"[source_manifest] Row {idx} ({sid}): forbidden phrase '{phrase}'")

    case_ids = set()
    observed_count = 0
    proposed_count = 0
    linked_source_refs = 0

    for idx, row in enumerate(evidence, start=2):
        cid = row["case_id"].strip()
        if not cid:
            errors.append(f"[comparative_evidence] Row {idx}: empty case_id")
            continue
        if cid in case_ids:
            errors.append(f"[comparative_evidence] Row {idx}: duplicate case_id '{cid}'")
        case_ids.add(cid)

        for req in (
            "case_or_institution",
            "evidence_status",
            "jurisdiction",
            "date_or_effective_period",
            "target_population",
            "employer_dependence_de_jure_vs_de_facto",
            "credential_portability",
            "opportunity_progression_and_caps",
            "provider_evaluation_and_accountability",
            "uncertainty_and_limits",
        ):
            if not row[req].strip():
                errors.append(f"[comparative_evidence] Row {idx} ({cid}): empty required field '{req}'")

        status = row["evidence_status"].strip()
        if status not in ALLOWED_EVIDENCE_STATUS:
            errors.append(
                f"[comparative_evidence] Row {idx} ({cid}): invalid evidence_status '{status}'"
            )

        raw_sids = [s.strip() for s in row["source_ids"].split("|") if s.strip()]
        if status.startswith("observed_") and not raw_sids:
            errors.append(
                f"[comparative_evidence] Row {idx} ({cid}): observed case must link at least one source_id"
            )
        for sid in raw_sids:
            linked_source_refs += 1
            if sid not in source_ids:
                errors.append(
                    f"[comparative_evidence] Row {idx} ({cid}): missing source_id '{sid}' in source_manifest.csv"
                )

        limits_lower = row["uncertainty_and_limits"].lower()
        if status == "proposed_untested":
            proposed_count += 1
            if "no empirical efficacy" not in limits_lower and "untested" not in limits_lower:
                errors.append(
                    f"[comparative_evidence] Row {idx} ({cid}): proposed_untested row must explicitly state untested/no empirical efficacy"
                )
            if "empirical efficacy confirmed" in limits_lower or "proven effective" in limits_lower:
                errors.append(
                    f"[comparative_evidence] Row {idx} ({cid}): proposed_untested row cannot claim proven empirical efficacy"
                )
        elif status.startswith("observed_"):
            observed_count += 1
            if status == "observed_contextual_non_equivalent" and "non-equivalent" not in limits_lower:
                errors.append(
                    f"[comparative_evidence] Row {idx} ({cid}): contextual non-equivalent row must flag non-equivalence in uncertainty_and_limits"
                )

        joined = " ".join(row.values()).lower()
        for phrase in FORBIDDEN_PHRASES:
            if phrase in joined:
                errors.append(f"[comparative_evidence] Row {idx} ({cid}): forbidden phrase '{phrase}'")

    stats = {
        "sources": len(sources),
        "cases": len(evidence),
        "observed_cases": observed_count,
        "proposed_cases": proposed_count,
        "linked_source_refs": linked_source_refs,
    }
    return len(errors) == 0, stats, errors


def main(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate SPARTACUS public institutional evidence files.")
    default_data_dir = Path(__file__).resolve().parent.parent / "data"
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=default_data_dir,
        help="Path to directory containing source_manifest.csv and comparative_institutional_evidence.csv",
    )
    args = parser.parse_args(argv)
    ok, stats, errors = validate_public_evidence(args.data_dir)
    print("=== SPARTACUS PUBLIC EVIDENCE VALIDATOR ===")
    print(f"Data directory: {args.data_dir}")
    print(f"Structural & referential stats: {stats}")
    print(
        "Scope note: Validates public CSV schema, referential integrity, and semantic guardrails only; "
        "does NOT verify confidential manuscripts or unavailable private raw archives."
    )
    if ok:
        print("RESULT: PASS (0 structural/referential/guardrail errors)")
        return 0
    print(f"RESULT: FAIL ({len(errors)} error(s))")
    for err in errors:
        print(f"  - {err}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
