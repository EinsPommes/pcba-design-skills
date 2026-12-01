#!/usr/bin/env python3
"""Validate an Apple accessory requirement set and derive its gate."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path


COLUMNS = (
    "requirement_id", "guideline_release", "section", "level", "summary",
    "applies_because", "owner_stage", "verification_ref", "evidence", "status",
)
LEVELS = {"shall", "should", "may"}
STATUSES = {"open", "verified", "failed", "deviation_pending", "deviation_approved", "blocked"}


def row_errors(row: dict[str, str]) -> list[str]:
    requirement = row.get("requirement_id") or "<missing id>"
    errors = []
    for column in ("requirement_id", "guideline_release", "section", "summary", "applies_because"):
        if not (row.get(column) or "").strip():
            errors.append(f"{requirement}: {column} is required")
    level = row.get("level", "")
    status = row.get("status", "")
    if level not in LEVELS:
        errors.append(f"{requirement}: level must be one of {sorted(LEVELS)}")
    if status not in STATUSES:
        errors.append(f"{requirement}: status must be one of {sorted(STATUSES)}")
    if level == "shall":
        if not (row.get("owner_stage") or "").strip():
            errors.append(f"{requirement}: a shall requirement needs an owner_stage")
        if not (row.get("verification_ref") or "").strip():
            errors.append(f"{requirement}: a shall requirement needs a verification_ref")
        if status.startswith("deviation"):
            errors.append(f"{requirement}: a shall requirement cannot take a deviation")
    if status in {"verified", "failed", "deviation_approved"} and not (row.get("evidence") or "").strip():
        errors.append(f"{requirement}: status {status} needs evidence")
    return errors


def validate(rows: list[dict[str, str]]) -> list[str]:
    if not rows:
        return ["requirement set is empty"]
    errors = []
    ids = [row.get("requirement_id") for row in rows]
    duplicates = sorted({value for value in ids if value and ids.count(value) > 1})
    if duplicates:
        errors.append(f"duplicate requirement_id: {duplicates}")
    releases = {(row.get("guideline_release") or "").strip() for row in rows}
    if len(releases) > 1:
        errors.append(f"mixed guideline releases: {sorted(releases)}")
    for row in rows:
        errors.extend(row_errors(row))
    return errors


def derive_gate(rows: list[dict[str, str]], errors: list[str]) -> str:
    statuses = {row.get("status") for row in rows}
    if errors or statuses & {"failed", "blocked"}:
        return "BLOCKED"
    if "deviation_pending" in statuses:
        return "USER_REVIEW"
    return "PASS"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_path", type=Path, nargs="?", default=Path(".pcba-workflow/accessory-requirements.csv"))
    args = parser.parse_args()

    try:
        with args.csv_path.open(encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            header = tuple(reader.fieldnames or ())
            rows = list(reader)
    except OSError as error:
        print(json.dumps({"status": "INVALID", "derived_gate": "BLOCKED", "errors": [str(error)]}, indent=2))
        return 1
    errors = [] if header == COLUMNS else [f"columns must be exactly {list(COLUMNS)}"]
    errors += validate(rows) if not errors else []
    gate = derive_gate(rows, errors)
    open_rows = sum(1 for row in rows if row.get("status") == "open")
    print(json.dumps({
        "status": "CONSISTENT" if not errors else "INVALID",
        "derived_gate": gate,
        "rows": len(rows),
        "open_rows": open_rows,
        "errors": errors,
    }, indent=2))
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
