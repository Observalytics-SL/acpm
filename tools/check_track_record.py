#!/usr/bin/env python3
"""
Check the track_record[] of an ACPM profile against the SC-006 outcome
summaries it cites (SPECIFICATION §N).

    python tools/check_track_record.py PROFILE [SUMMARY ...]

For every entry that has a summary_digest, the summary with that digest must
be among the SUMMARY files, and the entry's contract, period, version, issuer
and counts must equal the summary's. Entries without a summary_digest are
reported as unsupported claims. Exit code 0 means every entry was matched.

This compares documents. It does not verify signatures and it does not
recount outcome records; the SC-006 reference tooling does both
(`python -m adef verify`, `python -m adef check-summary`).
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
from typing import Any

COPIED = ("contract_id", "period", "runs_total", "verdicts")
COPIED_IF_PRESENT = ("agent_version", "expected_outcome", "issuer")


def _number(value: int | float) -> str:
    """Serialise a number the way ECMAScript (and so RFC 8785) does."""
    value = float(value)
    if not math.isfinite(value):
        raise ValueError("NaN and Infinity are not valid JSON")
    if value == 0:
        return "0"
    sign = "-" if value < 0 else ""
    mantissa, _, exponent = repr(abs(value)).partition("e")
    whole, _, fraction = mantissa.partition(".")
    fraction = "" if fraction == "0" else fraction
    digits = (whole + fraction).lstrip("0")
    point = len(whole) + int(exponent or 0)
    if whole == "0":
        point -= len(whole + fraction) - len(digits)
    digits = digits.rstrip("0")
    if 0 < point <= 21:
        if len(digits) <= point:
            return sign + digits.ljust(point, "0")
        return f"{sign}{digits[:point]}.{digits[point:]}"
    if -6 < point <= 0:
        return f"{sign}0.{'0' * -point}{digits}"
    tail = f".{digits[1:]}" if len(digits) > 1 else ""
    return f"{sign}{digits[0]}{tail}e{'+' if point > 0 else '-'}{abs(point - 1)}"


def canonical_json(value: Any) -> str:
    """RFC 8785 (JCS) canonical JSON."""
    if value is None or isinstance(value, (bool, str)):
        return json.dumps(value, ensure_ascii=False)
    if isinstance(value, (int, float)):
        return _number(value)
    if isinstance(value, (list, tuple)):
        return "[" + ",".join(map(canonical_json, value)) + "]"
    if isinstance(value, dict):
        keys = sorted(value, key=lambda k: k.encode("utf-16-be"))
        return "{" + ",".join(f"{canonical_json(k)}:{canonical_json(value[k])}" for k in keys) + "}"
    raise TypeError(f"not a JSON value: {type(value).__name__}")


def document_digest(document: dict[str, Any]) -> str:
    """SHA-256 over the canonical JSON of a document without its signature fields."""
    fields = ("signature", "signatures")
    plain = {k: v for k, v in document.items() if k not in fields}
    provenance = plain.get("provenance")
    if isinstance(provenance, dict) and any(k in provenance for k in fields):
        rest = {k: v for k, v in provenance.items() if k not in fields}
        if rest:
            plain["provenance"] = rest
        else:
            del plain["provenance"]
    return "sha256:" + hashlib.sha256(canonical_json(plain).encode("utf-8")).hexdigest()


def check(profile: dict[str, Any], summaries: list[dict[str, Any]]) -> tuple[list[str], list[str]]:
    """Return (errors, notes) for the profile's track_record[]."""
    errors: list[str] = []
    notes: list[str] = []
    by_digest = {document_digest(summary): summary for summary in summaries}
    agent_ids = {str(ref.get("id", "")).lower() for ref in profile.get("subject", {}).get("sc_refs", [])
                 if ref.get("standard") == "SC-006"}
    for index, entry in enumerate(profile.get("track_record", [])):
        where = f"track_record[{index}] ({entry.get('contract_id')})"
        counted = sum(entry["verdicts"].values())
        if counted > entry["runs_total"]:
            errors.append(f"{where}: the verdict counts add up to more than runs_total")
        digest = entry.get("summary_digest")
        if digest is None:
            notes.append(f"{where}: cites no outcome summary, so it is an unsupported claim")
            continue
        summary = by_digest.get(digest)
        if summary is None:
            errors.append(f"{where}: no summary with digest {digest} was given")
            continue
        if summary.get("sc_standard") != "SC-006" or "summary_id" not in summary:
            errors.append(f"{where}: the cited document is not an SC-006 outcome summary")
            continue
        if agent_ids and str(summary.get("agent_id", "")).lower() not in agent_ids:
            errors.append(f"{where}: the summary is about another agent than subject.sc_refs names")
        for key in COPIED:
            if entry.get(key) != summary.get(key):
                errors.append(f"{where}: {key} differs from the summary")
        for key in COPIED_IF_PRESENT:
            if key in entry and entry[key] != summary.get(key):
                errors.append(f"{where}: {key} differs from the summary")
        if "agent_version" in summary and "agent_version" not in entry:
            errors.append(f"{where}: the summary covers agent_version {summary['agent_version']} only; say so")
        unchecked = entry["runs_total"] - counted
        notes.append(f"{where}: matches its summary; {entry['verdicts']['verified']} of {entry['runs_total']} "
                     f"runs verified, {unchecked} not checked, issuer type "
                     f"{summary.get('issuer', {}).get('type')}")
    return errors, notes


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print(__doc__.strip())
        return 2

    def read(path: str) -> Any:
        with open(path, encoding="utf-8") as handle:
            return json.load(handle)

    profile = read(argv[1])
    if not profile.get("track_record"):
        print(f"{argv[1]}: no track_record")
        return 0
    errors, notes = check(profile, [read(path) for path in argv[2:]])
    for note in notes:
        print(f"  {note}")
    for error in errors:
        print(f"  ERROR  {error}")
    print(("INCONSISTENT  " if errors else "CONSISTENT  ") + argv[1])
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
