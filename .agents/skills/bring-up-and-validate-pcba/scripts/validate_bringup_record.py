#!/usr/bin/env python3
"""Validate a pcba-bringup-record-v1 file and derive its gate."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path
from typing import Any


SCHEMA = "pcba-bringup-record-v1"
PHASES = {"unpowered", "first_power", "bring_up", "function", "pre_compliance"}
CHECK_STATUSES = {"PASS", "FAIL", "BLOCKED", "NOT_RUN"}
GATES = {"PASS", "USER_REVIEW", "BLOCKED"}
SEVERITIES = {"critical", "major", "minor", "information"}
BLOCKING_SEVERITIES = {"critical", "major"}
FINDING_STATUSES = {"open", "resolved", "accepted"}
IMPLIED_CHANGES = {
    "product-definition", "netlist", "circuit", "mpn-package", "footprint",
    "placement", "routing", "bom", "cpl", "test-setup",
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest().upper()


def is_number(value: object) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def manifest_errors(record: dict[str, Any], record_dir: Path) -> list[str]:
    manifest = record.get("release_manifest") or {}
    relative = manifest.get("path")
    if not relative:
        return ["release_manifest.path is required"]
    path = record_dir / relative
    if not path.is_file():
        return [f"release manifest not found: {relative}"]
    if sha256(path) != str(manifest.get("sha256", "")).upper():
        return ["release manifest hash does not match; the record belongs to another release"]
    return []


def hazard_errors(record: dict[str, Any]) -> list[str]:
    present = record.get("hazardous_voltage_present")
    if not isinstance(present, bool):
        return ["hazardous_voltage_present must be true or false"]
    if present and not record.get("hazardous_voltage_authorization"):
        return ["hazardous voltage requires recorded authorization evidence"]
    return []


def measurement_errors(check_id: str, status: str, measurement: dict[str, Any]) -> list[str]:
    errors = []
    limits = [measurement.get(key) for key in ("limit_min", "limit_max")]
    has_limit = any(limit is not None for limit in limits)
    if has_limit and not str(measurement.get("limit_source", "")).strip():
        errors.append(f"{check_id}: limits need a limit_source")
    if status != "PASS":
        return errors
    value = measurement.get("value")
    if not is_number(value):
        return errors + [f"{check_id}: PASS needs a numeric measured value"]
    if not str(measurement.get("instrument", "")).strip():
        errors.append(f"{check_id}: PASS needs the instrument used")
    low, high = limits
    if low is not None and value < low:
        errors.append(f"{check_id}: value {value} is below limit_min {low}")
    if high is not None and value > high:
        errors.append(f"{check_id}: value {value} is above limit_max {high}")
    return errors


def check_errors(checks: list[dict[str, Any]]) -> list[str]:
    errors = []
    seen: set[str] = set()
    for check in checks:
        check_id = str(check.get("id", "")).strip()
        if not check_id or check_id in seen:
            errors.append(f"check id missing or duplicated: {check_id!r}")
            continue
        seen.add(check_id)
        if check.get("phase") not in PHASES:
            errors.append(f"{check_id}: invalid phase")
        if check.get("status") not in CHECK_STATUSES:
            errors.append(f"{check_id}: invalid status")
        if not isinstance(check.get("required"), bool):
            errors.append(f"{check_id}: required must be true or false")
        measurement = check.get("measurement")
        if check.get("status") == "PASS" and check.get("required") and not measurement:
            errors.append(f"{check_id}: a required PASS needs a measurement with a sourced limit")
        if measurement:
            errors.extend(measurement_errors(check_id, str(check.get("status")), measurement))
        if check.get("status") in {"PASS", "FAIL"} and not check.get("evidence"):
            errors.append(f"{check_id}: {check.get('status')} needs evidence")
    return errors


def tbd_errors(items: list[dict[str, Any]], passing_checks: set[str]) -> list[str]:
    errors = []
    for item in items:
        closed_by = item.get("closed_by")
        if closed_by is not None and closed_by not in passing_checks:
            errors.append(f"TBD-MEASURE {item.get('id')}: closed_by must name a PASS check")
    return errors


def finding_errors(findings: list[dict[str, Any]], checks: list[dict[str, Any]]) -> list[str]:
    errors = []
    check_ids = {check.get("id") for check in checks}
    for finding in findings:
        finding_id = finding.get("id")
        if finding.get("check_id") not in check_ids:
            errors.append(f"finding {finding_id}: unknown check_id")
        if finding.get("severity") not in SEVERITIES:
            errors.append(f"finding {finding_id}: invalid severity")
        if finding.get("status") not in FINDING_STATUSES:
            errors.append(f"finding {finding_id}: invalid status")
        if finding.get("implied_change") not in IMPLIED_CHANGES:
            errors.append(f"finding {finding_id}: implied_change must be one of {sorted(IMPLIED_CHANGES)}")
    reported = {finding.get("check_id") for finding in findings}
    for check in checks:
        if check.get("status") == "FAIL" and check.get("id") not in reported:
            errors.append(f"{check.get('id')}: FAIL needs a finding")
    return errors


def validate(record: dict[str, Any], record_dir: Path) -> list[str]:
    if record.get("schema") != SCHEMA:
        return [f"schema must be {SCHEMA}"]
    checks = record.get("checks") or []
    passing = {check.get("id") for check in checks if check.get("status") == "PASS"}
    errors = manifest_errors(record, record_dir) + hazard_errors(record)
    if not record.get("boards"):
        errors.append("boards must list at least one serial or identifier")
    if not checks:
        errors.append("checks must not be empty")
    errors += check_errors(checks)
    errors += tbd_errors(record.get("tbd_measure_items") or [], passing)
    errors += finding_errors(record.get("findings") or [], checks)
    if record.get("gate") not in GATES:
        errors.append("gate must be PASS, USER_REVIEW, or BLOCKED")
    return errors


def derive_gate(record: dict[str, Any], errors: list[str]) -> str:
    if errors:
        return "BLOCKED"
    checks = record.get("checks") or []
    findings = record.get("findings") or []
    if any(check.get("required") and check.get("status") != "PASS" for check in checks):
        return "BLOCKED"
    if any(item.get("closed_by") is None for item in record.get("tbd_measure_items") or []):
        return "BLOCKED"
    open_findings = [finding for finding in findings if finding.get("status") == "open"]
    if any(finding.get("severity") in BLOCKING_SEVERITIES for finding in open_findings):
        return "BLOCKED"
    needs_review = open_findings or any(finding.get("status") == "accepted" for finding in findings)
    return "USER_REVIEW" if needs_review else "PASS"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("record", type=Path, nargs="?", default=Path(".pcba-workflow/bringup-record.json"))
    parser.add_argument("--require-pass", action="store_true", help="exit nonzero unless the derived gate is PASS")
    args = parser.parse_args()

    try:
        record = json.loads(args.record.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        print(json.dumps({"status": "BLOCKED", "derived_gate": "BLOCKED", "errors": [f"cannot read record: {error}"]}, indent=2))
        return 1
    errors = validate(record, args.record.parent)
    derived = derive_gate(record, errors)
    if record.get("gate") in GATES and record.get("gate") != derived:
        errors.append(f"declared gate {record.get('gate')} does not match derived gate {derived}")
    consistent = not errors
    print(json.dumps({
        "status": "CONSISTENT" if consistent else "INVALID",
        "derived_gate": derived,
        "errors": errors,
    }, indent=2))
    if not consistent:
        return 1
    return 1 if args.require_pass and derived != "PASS" else 0


if __name__ == "__main__":
    raise SystemExit(main())
