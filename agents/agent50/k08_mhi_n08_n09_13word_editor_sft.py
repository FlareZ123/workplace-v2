#!/usr/bin/env python3
"""Source-pinned, redacted K08 tests for MHI-selected equal-width caption editors."""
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
    value = re.sub(r"[^a-z0-9\s]", " ", value)
    return re.sub(r"\s+", " ", value).strip()


def pack_lsb(bits: list[int]) -> int:
    return sum((bit & 1) << index for index, bit in enumerate(bits))


def parse_notes(raw: bytes) -> dict[int, str]:
    notes: dict[int, str] = {}
    pattern = rb"^N(\d{2}) / (\w+) \[censored\]\n([^\n]+)$"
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
    raw = (root / "evidence/crew/noticeboard-and-desk-notes.txt").read_bytes()
    if hashlib.sha256(raw).hexdigest() != CREW_SHA256:
        raise ValueError("crew source pin mismatch")
    notes = parse_notes(raw)

    n20 = notes[20]
    n20_words = words(n20)
    n20_bits = [ord(char) & 1 for char in n20]
    mhi = bytes(pack_lsb(n20_bits[offset:offset + 8]) for offset in (0, 8, 16))
    if mhi != b"MHI":
        raise ValueError("MHI source selector did not reproduce")
    note_ids = [byte - ord("A") + 1 for byte in mhi]
    if note_ids != [13, 8, 9]:
        raise ValueError("MHI note-address mapping changed")

    scene = words(notes[13])
    photo = words(notes[8])
    galley = words(notes[9])
    if (len(scene), len(photo), len(galley)) != (22, 13, 13):
        raise ValueError("MHI donor widths changed")

    routing = json.loads((root / "evidence/recovery-routing.json").read_text())
    acceptance = json.loads((root / "acceptance.json").read_text())
    nonce = bytes.fromhex(routing["K08"]["desk_nonce"])
    target = bytes.fromhex(acceptance["slot_sha256"]["K08"])

    # Two-row hypothesis: continue the raw N20 LOW-BIT stream for 13 positions.
    selector13 = n20_bits[24:37]
    if len(selector13) != 13:
        raise ValueError("missing 13-bit source continuation")
    two_rows = [photo, galley]
    two_candidates: list[str] = []
    for polarity in (0, 1):
        tokens = [two_rows[bit ^ polarity][index] for index, bit in enumerate(selector13)]
        two_candidates.append(" ".join(tokens))
    if two_candidates[0] == two_candidates[1]:
        raise ValueError("two fixed polarity branches unexpectedly collapsed")
    two_original_hits = sum(slot_hash(component(text, nonce)) == target for text in two_candidates)

    # Synthetic control only: plant one 13-bit mask and recover it uniquely over
    # the 8,192-mask space. The original target is never searched over that space.
    plant_mask = PLANT_MASK & MASK13
    plant_tokens = [two_rows[(plant_mask >> index) & 1][index] for index in range(13)]
    plant_target = slot_hash(component(" ".join(plant_tokens), nonce))
    planted_hits = 0
    for mask in range(1 << 13):
        tokens = [two_rows[(mask >> index) & 1][index] for index in range(13)]
        if slot_hash(component(" ".join(tokens), nonce)) == plant_target:
            planted_hits += 1
    if planted_hits != 1:
        raise AssertionError("synthetic full-mask control was not unique")

    # Four-row hypothesis: MHI donor order, then the originating N20 13-token
    # payload as row four. N23's margin cue motivates the N13 tail-13 row.
    n20_payload = n20_words[6:19]
    four_rows = [scene[-13:], photo, galley, n20_payload]
    if [len(row) for row in four_rows] != [13, 13, 13, 13]:
        raise ValueError("four-row editor width mismatch")
    selector26 = n20_bits[24:50]
    if len(selector26) != 26:
        raise ValueError("missing 26-bit source continuation")
    codes = [selector26[i] + 2 * selector26[i + 1] for i in range(0, 26, 2)]
    four_tokens = [four_rows[code][index] for index, code in enumerate(codes)]
    four_candidate = " ".join(four_tokens)
    four_original_hit = slot_hash(component(four_candidate, nonce)) == target

    print(json.dumps({
        "source_pin": "PASS",
        "mhi_selector": "PASS",
        "mhi_note_ids": note_ids,
        "mhi_donor_word_counts": [len(scene), len(photo), len(galley)],
        "two_row_assignments": len(two_candidates),
        "two_row_original_hits": two_original_hits,
        "two_row_planted_full_mask_hits": planted_hits,
        "four_row_word_counts": [len(row) for row in four_rows],
        "four_row_code_histogram": [codes.count(code) for code in range(4)],
        "four_row_hypothesis_assignments": 1,
        "four_row_original_hits": int(four_original_hit),
        "candidate_wording_printed": False,
        "nonce_or_target_printed": False,
    }, sort_keys=True))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: k08_mhi_n08_n09_13word_editor_sft.py ROOT")
    main(sys.argv[1])
