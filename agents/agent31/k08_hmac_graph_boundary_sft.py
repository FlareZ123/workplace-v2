#!/usr/bin/env python3
"""K08 HMAC note-graph boundary: draft-role holdout + direct cycle carrier.

The runner tests whether the label-stripped note HMAC/LOW-BIT graph can act as
an author-version operation and whether its four-note cycle directly carries
the opaque 16-byte K08 component in a contiguous character-bitplane window.
It emits selectors and aggregate counts only; never candidate bytes or text.
"""
from __future__ import annotations
import hashlib
import hmac
import json
import re
import sys
from pathlib import Path

CREW_SHA = "13f2318ccc54f35b590a2d76b3a80244fe24d70f0699c67c05858e8b8983c5cb"
ROUTE_SHA = "f8fcbca73d23bf1066edb88c088f89cd24cf22e7c78a4a412166254a4764d8a5"
ACCEPTANCE_SHA = "681739241b757b471acca4c0fef9d9d97e9493883887736d5db3b92bfb0c137f"


def normalize(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    return " ".join(text.split())


def parse_notes(raw: bytes) -> dict[int, str]:
    matches = re.findall(r"(?m)^N(\d{2}) / [^\n]*\n([^\n]+)$", raw.decode("utf-8"))
    notes = {int(number): body.strip() for number, body in matches}
    if set(notes) != set(range(1, 25)):
        raise AssertionError(f"expected N01..N24, found {len(notes)} numbered records")
    return notes


def selector(body: str, key: bytes) -> int:
    mac = hmac.new(key, normalize(body).encode("utf-8"), hashlib.sha256).digest()[:16]
    packed = [sum((mac[8 * byte + bit] & 1) << bit for bit in range(8)) for byte in range(2)]
    hex_chars = f"{packed[0]:02X}{packed[1]:02X}"
    return sum((ord(ch) & 1) << bit for bit, ch in enumerate(hex_chars))


def pack(chars: str, plane: int, lsb_first: bool, reverse: bool) -> bytes:
    if len(chars) != 128:
        raise AssertionError("component window must be exactly 128 characters")
    bits = [(ord(char) >> plane) & 1 for char in chars]
    data = bytes(
        sum(bits[index * 8 + bit] << (bit if lsb_first else 7 - bit) for bit in range(8))
        for index in range(16)
    )
    return data[::-1] if reverse else data


def main(root: Path) -> None:
    root = Path(root)
    crew_raw = (root / "evidence/crew/noticeboard-and-desk-notes.txt").read_bytes()
    route_raw = (root / "evidence/recovery-routing.json").read_bytes()
    acceptance_raw = (root / "acceptance.json").read_bytes()
    assert hashlib.sha256(crew_raw).hexdigest() == CREW_SHA
    assert hashlib.sha256(route_raw).hexdigest() == ROUTE_SHA
    assert hashlib.sha256(acceptance_raw).hexdigest() == ACCEPTANCE_SHA

    notes = parse_notes(crew_raw)
    route_doc = json.loads(route_raw)
    acceptance = json.loads(acceptance_raw)
    key = bytes.fromhex(route_doc["K08"]["desk_nonce"])
    target = acceptance["slot_sha256"]["K08"]

    stripped = {
        number: (body.split(":", 1)[1].strip() if ":" in body else body)
        for number, body in notes.items()
    }
    stripped_graph = {number: selector(body, key) for number, body in stripped.items()}
    full_graph = {number: selector(body, key) for number, body in notes.items()}

    assert [stripped_graph[number] for number in (12, 11, 13, 9)] == [11, 13, 9, 12]
    assert [full_graph[number] for number in (12, 11, 13, 9)] == [2, 2, 9, 4]
    assert (stripped_graph[1], stripped_graph[2], stripped_graph[6]) == (6, 13, 10)
    assert (full_graph[1], full_graph[2], full_graph[6]) == (0, 0, 9)
    assert "first draft" in notes[2].split(":", 1)[0].lower()
    assert "second desk draft" in notes[6].split(":", 1)[0].lower()

    chains = {
        "stripped_cycle_once": (stripped, [12, 11, 13, 9]),
        "stripped_cycle_closed": (stripped, [12, 11, 13, 9, 12]),
        "full_label_cycle_once_control": (notes, [12, 11, 13, 9]),
        "full_label_cycle_closed_control": (notes, [12, 11, 13, 9, 12]),
    }

    planted_source = "".join(stripped[number] for number in (12, 11, 13, 9))[:128]
    planted_digest = hashlib.sha256(pack(planted_source, 0, True, False)).hexdigest()
    synthetic = b"PLANTED 16 BYTES"
    assert len(synthetic) == 16
    encoded = "".join("a" if ((byte >> bit) & 1) else "b" for byte in synthetic for bit in range(8))
    assert pack(encoded, 0, True, False) == synthetic

    details = {}
    total_checks = original_hits = planted_hits = 0
    for name, (body_map, identifiers) in chains.items():
        checks = hits = plants = 0
        for separator in ("", " ", "\n"):
            joined = separator.join(body_map[number] for number in identifiers)
            for offset in range(max(0, len(joined) - 127)):
                window = joined[offset : offset + 128]
                for plane in range(8):
                    for lsb_first in (False, True):
                        for reverse in (False, True):
                            digest = hashlib.sha256(pack(window, plane, lsb_first, reverse)).hexdigest()
                            checks += 1
                            hits += digest == target
                            plants += digest == planted_digest
        details[name] = {"checks": checks, "original_hits": hits, "planted_hits": plants}
        total_checks += checks
        original_hits += hits
        planted_hits += plants

    assert total_checks == 98_720, total_checks
    assert original_hits == 0, original_hits
    assert planted_hits == 2, planted_hits
    print(json.dumps({
        "source_pins": "PASS",
        "label_stripped_selectors": {"N01": 6, "N02": 13, "N06": 10},
        "full_label_selectors": {"N01": 0, "N02": 0, "N06": 9},
        "known_first_to_second_role_edge_predicted": False,
        "four_note_cycle": "label-stripped only",
        "full_label_cycle_controls": {"N12": 2, "N11": 2, "N13": 9, "N09": 4},
        "synthetic_opaque_roundtrip": "PASS",
        "checks": total_checks,
        "original_k08_component_hits": original_hits,
        "planted_source_window_control_hits": planted_hits,
        "chains": details,
        "candidate_bytes_or_text_printed": False,
    }, sort_keys=True))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: SCRIPT resources-root")
    main(Path(sys.argv[1]))
