#!/usr/bin/env python3
"""Reproduce the source-fixed N01 collective-voice K08 test without logging text."""

from __future__ import annotations

import argparse
import hashlib
import hmac
import json
import re
from pathlib import Path


def locate(root: Path, repo_path: str, archive_path: str) -> Path:
    for relative in (repo_path, archive_path):
        candidate = root / relative
        if candidate.is_file():
            return candidate
    raise FileNotFoundError(f"required source not found: {repo_path}")


def extract_n01(path: Path) -> str:
    lines = path.read_text(encoding="utf-8").splitlines()
    for index, line in enumerate(lines):
        if line.startswith("N01 /"):
            if index + 1 >= len(lines):
                break
            body = lines[index + 1].strip()
            body = re.sub(
                r"^For the photograph of the empty bench:\s*",
                "",
                body,
                flags=re.IGNORECASE,
            )
            return body
    raise ValueError("N01 body not found")


def collective_voice_edit(source: str) -> str:
    """Convert only N01's second-person subject and possessive to first-person plural."""
    edited, subject_count = re.subn(r"\byou have\b", "we have", source, count=1)
    edited, possessive_count = re.subn(r"\byour tea\b", "our tea", edited, count=1)
    if subject_count != 1 or possessive_count != 1:
        raise ValueError("the source-fixed N01 person/number edit did not apply exactly once")
    return edited


def normalize(phrase: str) -> str:
    # Route-sheet rule: lowercase ASCII alphanumeric text; punctuation becomes
    # separators; collapse whitespace.
    return " ".join(re.sub(r"[^a-z0-9\s]", " ", phrase.lower()).split())


def component(phrase: str, nonce: bytes) -> bytes:
    return hmac.new(nonce, normalize(phrase).encode("ascii"), hashlib.sha256).digest()[:16]


def check(phrase: str, nonce: bytes, target: str) -> bool:
    digest = hashlib.sha256(component(phrase, nonce)).hexdigest()
    return hmac.compare_digest(digest, target.lower())


def self_test(nonce: bytes) -> bool:
    source = "you have finished your shift."
    expected = "we have finished our shift."
    edited = collective_voice_edit(source)
    if normalize(edited) != normalize(expected):
        return False
    synthetic_target = hashlib.sha256(component(expected, nonce)).hexdigest()
    return check(edited, nonce, synthetic_target)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2])
    args = parser.parse_args()
    root = args.root.resolve()

    crew_path = locate(
        root,
        "resources/evidence/crew/noticeboard-and-desk-notes.txt",
        "evidence/crew/noticeboard-and-desk-notes.txt",
    )
    route_path = locate(
        root,
        "resources/evidence/recovery-routing.json",
        "evidence/recovery-routing.json",
    )
    acceptance_path = locate(root, "resources/acceptance.json", "acceptance.json")

    crew_bytes = crew_path.read_bytes()
    source = extract_n01(crew_path)
    edited = collective_voice_edit(source)

    route = json.loads(route_path.read_text(encoding="utf-8"))
    acceptance = json.loads(acceptance_path.read_text(encoding="utf-8"))
    nonce = bytes.fromhex(route["K08"]["desk_nonce"])
    target = acceptance["slot_sha256"]["K08"]

    matched = check(edited, nonce, target)
    test_ok = self_test(nonce)
    output = {
        "operation": "N01 second-person subject/possessive -> first-person plural; preserve all other tokens and order",
        "source_sha256": hashlib.sha256(crew_bytes).hexdigest(),
        "candidate_count": 1,
        "candidate_tokens": len(normalize(edited).split()),
        "synthetic_self_test": "PASS" if test_ok else "FAIL",
        "K08": "MATCH" if matched else "NO_MATCH",
        "candidate_text": "REDACTED",
        "component_bytes": "NOT_EMITTED",
    }
    print(json.dumps(output, sort_keys=True))
    return 0 if test_ok else 2


if __name__ == "__main__":
    raise SystemExit(main())
