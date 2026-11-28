#!/usr/bin/env python3
"""Source-pinned deterministic K08 editor: P20 VOICES -> generated SEATS."""
from __future__ import annotations

import hashlib
import hmac
import json
from pathlib import Path
import re
import sys

CREW_SHA256 = "13f2318ccc54f35b590a2d76b3a80244fe24d70f0699c67c05858e8b8983c5cb"
ROUTE_SHA256 = "f8fcbca73d23bf1066edb88c088f89cd24cf22e7c78a4a412166254a4764d8a5"
ACCEPTANCE_SHA256 = "681739241b757b471acca4c0fef9d9d97e9493883887736d5db3b92bfb0c137f"
N02_HMAC16 = "BF889359B0303F2B2B2FD96AE841210B"
P20_SHA256 = "4b3350e5b34e40cc9dd1ba53d926ef0455888aa056aac4ba7da141569664e95c"
EDITOR_OUTPUT_SLOT = "48a34d4dc562b336417f46ade0871dfe12033ef12543f9887d744d1c1c815b4d"
WORD_RE = re.compile(r"[A-Za-z0-9]+")


def words(text: str) -> list[str]:
    return [w.lower() for w in WORD_RE.findall(text)]


def low_bit(text: str) -> int:
    chars = [c for c in text.upper() if c.isalnum()]
    return sum((ord(c) & 1) << i for i, c in enumerate(chars))


def normalize(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    return " ".join(text.split())


def hmac16(text: str, nonce: bytes) -> bytes:
    return hmac.new(nonce, normalize(text).encode(), hashlib.sha256).digest()[:16]


def slot(text: str, nonce: bytes) -> str:
    return hashlib.sha256(hmac16(text, nonce)).hexdigest()


def load_notes(text: str) -> dict[int, list[str]]:
    out: dict[int, list[str]] = {}
    for m in re.finditer(r"^N(\d{2}) / \w+ \[censored\]\n([^\n]+)$", text, re.M):
        line = m.group(2)
        body = line.split(": ", 1)[1] if ": " in line else line
        out[int(m.group(1))] = words(body)
    assert set(out) == set(range(1, 25))
    return out


def main() -> None:
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("resources")
    crew_raw = (root / "evidence" / "crew" / "noticeboard-and-desk-notes.txt").read_bytes()
    route_raw = (root / "evidence" / "recovery-routing.json").read_bytes()
    acceptance_raw = (root / "acceptance.json").read_bytes()
    assert hashlib.sha256(crew_raw).hexdigest() == CREW_SHA256
    assert hashlib.sha256(route_raw).hexdigest() == ROUTE_SHA256
    assert hashlib.sha256(acceptance_raw).hexdigest() == ACCEPTANCE_SHA256

    notes = load_notes(crew_raw.decode())
    n20 = notes[20]
    anchors = ["sea", "night", "voices", "table"]
    positions = [n20.index(x) for x in anchors]
    assert positions == sorted(positions)

    # Existing source program: terminal letters ATSE; WRAP by LOW BIT(BIT)=2;
    # then THE END OF VOICES supplies the terminal S, yielding SEATS.
    atse = "".join(x[-1] for x in anchors)
    assert atse == "atse"
    wrap = low_bit("BIT")
    assert wrap == 2
    seat = atse[wrap:] + atse[:wrap]
    assert seat == "seat"
    seats = seat + anchors[2][-1]
    assert seats == "seats"
    assert low_bit(seats) == 23

    # Fixed overlap-selected P20 payload, established independently.
    p20_words = n20[6:19]
    p20 = " ".join(p20_words)
    assert hashlib.sha256(p20.encode()).hexdigest() == P20_SHA256
    assert p20_words.count("voices") == 1

    edited = " ".join(seats if w == "voices" else w for w in p20_words)
    route = json.loads(route_raw)
    acceptance = json.loads(acceptance_raw)
    nonce = bytes.fromhex(route["K08"]["desk_nonce"])
    target = acceptance["slot_sha256"]["K08"].lower()

    assert hmac16(" ".join(notes[2]), nonce).hex().upper() == N02_HMAC16
    out_slot = slot(edited, nonce)
    assert out_slot == EDITOR_OUTPUT_SLOT
    assert out_slot != target

    print({
        "source_pins": "PASS",
        "generated_token": seats.upper(),
        "generated_token_low_bit": low_bit(seats),
        "fixed_p20_sha256": P20_SHA256,
        "deterministic_substitutions": 1,
        "complete_outputs_tested": 1,
        "original_k08_hits": 0,
        "historical_n02_hmac16_fixture": "PASS",
        "candidate_wording_printed": False,
    })


if __name__ == "__main__":
    main()
