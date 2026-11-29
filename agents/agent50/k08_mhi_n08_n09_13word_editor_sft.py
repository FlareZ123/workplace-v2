#!/usr/bin/env python3
"""Source-pinned, redacted K08 test for the MHI-selected equal-width caption pair."""
from __future__ import annotations

import hashlib
import hmac
import json
from pathlib import Path
import re
import sys

CREW_SHA256 = "13f2318ccc54f35b590a2d76b3a80244fe24d70f0699c67c05858e8b8983c5cb"
PLANT_MASK = 0x15A3
MASK13 = (1 << 13) - 1


def words(value: str) -> list[str]:
    return re.findall(r"[A-Za-z0-9]+", value.lower())


def normalize(value: str) -> str:
    value = value.lower()
    value = re.sub(r"[^a-z0-9\\s]", " ", value)
    return re.sub(r"\\s+", " ", value).strip()


def pack_lsb(bits: list[int]) -> int:
    return sum((bit & 1) << index for index, bit in enumerate(bits))


def parse_notes(raw: bytes) -> dict[int, str]:
    notes: dict[int, str] = {}
    pattern = rb"^N(\\d{2}) / (\\w+) \\[censored\\]\\n([^\\n]+)$"
    for match in re.finditer(pattern, raw, re.M):
        number = int(match.group(1))
        line = match.group(3).decode("utf-8")
        notes[number] = line.split(": ", 1)[1] if ": " in line else line
    if set(notes) != set(range(1, 25)):
        raise ValueError("expected the complete 24-note source")
    return notes


def component(phrase: str, nonce: bytes) -> bytes:
    normalized = normalize(phrase).encode("utf-8")
    return hmac.new(nonce, normalized, hashlib.sha256).digest()[:16]


def slot_hash(value: bytes) -> bytes:
    return hashlib.sha256(value).digest()


def main(root_arg: str) -> None:
    root = Path(root_arg)
    crew_path = root / "evidence/crew/noticeboard-and-desk-notes.txt"
    raw = crew_path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != CREW_SHA256:
        raise ValueError("crew source pin mismatch")
    notes = parse_notes(raw)

    # Existing source-only MHI selector: the first 24 raw N20 body LSBs.
    n20 = notes[20]
    n20_bits = [ord(char) & 1 for char in n20]
    mhi = bytes(pack_lsb(n20_bits[offset:offset + 8]) for offset in (0, 8, 16))
    if mhi != b"MHI":
        raise ValueError("MHI source selector did not reproduce")
    note_ids = [byte - ord("A") + 1 for byte in mhi]
    if note_ids != [13, 8, 9]:
        raise ValueError("MHI note-address mapping changed")

    # The selected caption pair is equal-width and source-fixed.
    scene_count = len(words(notes[13]))
    photo = words(notes[8])
    galley = words(notes[9])
    if (scene_count, len(photo), len(galley)) != (22, 13, 13):
        raise ValueError("MHI donor widths changed")

    # Continue the same raw N20 LOW-BIT stream immediately after the MHI head.
    selector = n20_bits[24:37]
    if len(selector) != 13:
        raise ValueError("missing 13-bit source continuation")

    routing = json.loads((root / "evidence/recovery-routing.json").read_text())
    acceptance = json.loads((root / "acceptance.json").read_text())
    nonce = bytes.fromhex(routing["K08"]["desk_nonce"])
    target = bytes.fromhex(acceptance["slot_sha256"]["K08"])

    # Only the two source-fixed row polarities are original-target candidates.
    candidates: list[str] = []
    for polarity in (0, 1):
        tokens = [
            (galley if (bit ^ polarity) else photo)[index]
            for index, bit in enumerate(selector)
        ]
        candidates.append(" ".join(tokens))
    if candidates[0] == candidates[1]:
        raise ValueError("the two fixed polarity branches unexpectedly collapsed")
    original_hits = sum(slot_hash(component(text, nonce)) == target for text in candidates)

    # Synthetic control: plant one 13-bit row mask, then prove its complete
    # 16-byte component target is unique across the 8,192-mask control space.
    plant_mask = PLANT_MASK & MASK13
    plant_tokens = [
        (galley if ((plant_mask >> index) & 1) else photo)[index]
        for index in range(13)
    ]
    plant_target = slot_hash(component(" ".join(plant_tokens), nonce))
    planted_hits = 0
    for mask in range(1 << 13):
        tokens = [
            (galley if ((mask >> index) & 1) else photo)[index]
            for index in range(13)
        ]
        if slot_hash(component(" ".join(tokens), nonce)) == plant_target:
            planted_hits += 1

    if planted_hits != 1:
        raise AssertionError("synthetic full-mask control was not unique")

    print(json.dumps({
        "source_pin": "PASS",
        "mhi_selector": "PASS",
        "mhi_note_ids": note_ids,
        "selected_word_counts": [scene_count, len(photo), len(galley)],
        "selector_bits": len(selector),
        "source_fixed_original_assignments": len(candidates),
        "original_commitment_hits": original_hits,
        "synthetic_full_mask_control_hits": planted_hits,
        "candidate_wording_printed": False,
        "nonce_or_target_printed": False,
    }, sort_keys=True))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: k08_mhi_n08_n09_13word_editor_sft.py ROOT")
    main(sys.argv[1])
