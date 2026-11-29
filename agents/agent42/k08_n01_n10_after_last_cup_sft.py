"""Bounded K08 test: N01 photo opening plus N10's final time clause.

The candidate is built in memory and is never printed. The checker emits only
PASS/NO_MATCH so neither wording nor the derived component enters public logs.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "work"))
import h17_check_phrase as phrase_checker  # noqa: E402

NOTES = ROOT / "resources/evidence/crew/noticeboard-and-desk-notes.txt"
ROUTE = ROOT / "resources/evidence/recovery-routing.json"
ACCEPTANCE = ROOT / "resources/acceptance.json"


def note_body(source: str, note_id: str) -> str:
    prefix = f"{note_id} /"
    for line in source.splitlines():
        if line.startswith(prefix):
            return line.split(": ", 1)[1]
    raise ValueError("required note not found")


def tokens(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


def construct_candidate(source: str) -> str:
    """Copy N01's four-token visual opening and N10's final four-token clause."""
    photo = tokens(note_body(source, "N01"))
    desk = tokens(note_body(source, "N10"))
    if len(photo) < 4 or len(desk) < 4:
        raise ValueError("source note is shorter than the frozen extraction")
    return " ".join(photo[:4] + desk[-4:])


def main() -> int:
    try:
        source = NOTES.read_text(encoding="utf-8")
        candidate = construct_candidate(source)
        route = json.loads(ROUTE.read_text(encoding="utf-8"))
        acceptance = json.loads(ACCEPTANCE.read_text(encoding="utf-8"))
        nonce = bytes.fromhex(route["K08"]["desk_nonce"])
        target = acceptance["slot_sha256"]["K08"]
        accepted = phrase_checker.matches(candidate, nonce, target)
    except (OSError, ValueError, KeyError, TypeError, json.JSONDecodeError):
        status, code = "ERROR", 2
    else:
        status = "PASS" if accepted else "NO_MATCH"
        code = 0 if accepted else 1

    print(json.dumps({
        "hypothesis": "N01-opening-plus-N10-final-clause",
        "status": status,
    }))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
