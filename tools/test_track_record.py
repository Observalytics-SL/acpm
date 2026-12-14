#!/usr/bin/env python3
"""
Tests for the fields added in ACPM 1.1: track_record[], subject.identifiers[],
sla.basis, provenance.signatures[] and the compliance values shared with SC-006.

Usage:
    python tools/test_track_record.py
"""
from __future__ import annotations

import copy
import json
import subprocess
import sys
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

from check_track_record import check as check_track_record, document_digest  # noqa: E402

SCHEMA = json.loads((ROOT / "schema" / "profile.schema.json").read_text(encoding="utf-8"))
VALIDATOR = Draft202012Validator(SCHEMA)
failures = checks = 0


def check(name: str, ok: bool, detail: object = "") -> None:
    global failures, checks
    checks += 1
    failures += not ok
    print(f"  {'✓' if ok else 'FAIL'}  {name}" + (f"  [{detail}]" if not ok else ""))


def valid(profile: dict) -> bool:
    return not list(VALIDATOR.iter_errors({k: v for k, v in profile.items() if k != "x-sc-schema"}))


def has(errors: list[str], text: str) -> bool:
    return any(text in error for error in errors)


profile = json.loads((ROOT / "examples" / "invoice-chaser-profile.json").read_text(encoding="utf-8"))
summary = json.loads((ROOT / "tests" / "track-record" / "outcome-summary.json").read_text(encoding="utf-8"))

print("\nSchema")
check("the 1.1 example is valid", valid(profile))
old = {"sc_standard": "SC-014", "sc_version": "1.0.0", "subject": {"subject_type": "agent", "name": "Old"},
       "sla": {"uptime_pct": 99.0}, "compliance": {"pii_handling": "forbidden", "data_residency": ["EU"]},
       "provenance": {"signature": "c2lnbmF0dXJl"}}
check("a 1.0 profile with the old values and a bare signature is still valid", valid(old))
new = copy.deepcopy(old)
new["compliance"] = {"pii_handling": "reject", "data_residency": ["global"]}
new["sla"]["basis"] = "observed"
check("the values shared with SC-006 and sla.basis are accepted", valid(new))
for label, change in (
    ("a track record entry without a verdict count", lambda p: p["track_record"][0]["verdicts"].pop("not_achieved")),
    ("a track record entry without a period", lambda p: p["track_record"][0].pop("period")),
    ("an identifier without a value", lambda p: p["subject"]["identifiers"][0].pop("value")),
    ("an unknown identifier type", lambda p: p["subject"]["identifiers"][0].update(type="passport")),
    ("a signature that is not a detached JWS", lambda p: p["provenance"].update(signatures=["abc"])),
    ("an unknown sla.basis", lambda p: p["sla"].update(basis="hoped")),
):
    broken = copy.deepcopy(profile)
    change(broken)
    check(f"{label} is rejected", not valid(broken))

print("\nTrack record against its summary")
errors, notes = check_track_record(profile, [summary])
check("the example matches the summary it cites", not errors and len(notes) == 1, errors)
check("the digest ignores the summary's signatures",
      document_digest({k: v for k, v in summary.items() if k != "signatures"})
      == profile["track_record"][0]["summary_digest"])
better = copy.deepcopy(profile)
better["track_record"][0]["verdicts"] = {"verified": 2, "not_achieved": 0, "unable_to_confirm": 0}
check("improved counts are found", has(check_track_record(better, [summary])[0], "verdicts differs"))
longer = copy.deepcopy(profile)
longer["track_record"][0]["period"]["start"] = "2026-01-01T00:00:00Z"
check("a stretched period is found", has(check_track_record(longer, [summary])[0], "period differs"))
unversioned = copy.deepcopy(profile)
del unversioned["track_record"][0]["agent_version"]
check("dropping the version the summary is limited to is found",
      has(check_track_record(unversioned, [summary])[0], "agent_version"))
check("a missing summary is an error", has(check_track_record(profile, [])[0], "no summary with digest"))
edited = {**summary, "runs_total": 1}
check("a changed summary no longer has the cited digest",
      has(check_track_record(profile, [edited])[0], "no summary with digest"))
other = copy.deepcopy(profile)
other["subject"]["sc_refs"][0]["id"] = "ffffffff-0001-4000-8000-000000000001"
check("a summary about another agent is found", has(check_track_record(other, [summary])[0], "another agent"))
bare = copy.deepcopy(profile)
del bare["track_record"][0]["summary_digest"]
errors, notes = check_track_record(bare, [summary])
check("an entry that cites no summary is reported as unsupported, not as an error",
      not errors and has(notes, "unsupported claim"))
over = copy.deepcopy(bare)
over["track_record"][0]["runs_total"] = 1
check("counts above runs_total are an error", has(check_track_record(over, [])[0], "more than runs_total"))

print("\nCommand line")
script = str(ROOT / "tools" / "check_track_record.py")
done = subprocess.run([sys.executable, script, str(ROOT / "examples" / "invoice-chaser-profile.json"),
                       str(ROOT / "tests" / "track-record" / "outcome-summary.json")],
                      capture_output=True, text=True)
check("the example is reported consistent", done.returncode == 0 and "CONSISTENT" in done.stdout, done.stdout)
done = subprocess.run([sys.executable, script, str(ROOT / "examples" / "invoice-chaser-profile.json")],
                      capture_output=True, text=True)
check("without the summary it is not", done.returncode == 1 and "INCONSISTENT" in done.stdout, done.stdout)

print("\n" + "─" * 55)
if failures:
    print(f"  FAILED  —  {failures} of {checks} checks failed")
    sys.exit(1)
print(f"  ALL GOOD  —  {checks}/{checks} checks passed")
