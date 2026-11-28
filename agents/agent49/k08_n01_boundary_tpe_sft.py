#!/usr/bin/env python3
"""Source-pinned N01 boundary-window application of the established LOWBIT emitter."""
from __future__ import annotations

from hashlib import sha256
from pathlib import Path
import re

CREW_SHA256 = "13f2318ccc54f35b590a2d76b3a80244fe24d70f0699c67c05858e8b8983c5cb"


def lowbit(word: str) -> int:
    return sum((ord(c.lower()) & 1) << i for i, c in enumerate(word))


def lower_if_even(value: int) -> int:
    return value + 1 if value % 2 == 0 else value


def main() -> None:
    root = Path(__file__).resolve().parents[2]
    raw = (root / "resources/evidence/crew/noticeboard-and-desk-notes.txt").read_bytes()
    assert sha256(raw).hexdigest() == CREW_SHA256

    notes: dict[int, list[str]] = {}
    for m in re.finditer(
        r"^N(\d{2}) / (\w+) \[censored\]\n([^\n]+)$",
        raw.decode("utf-8"),
        re.M,
    ):
        n = int(m.group(1))
        line = m.group(3)
        body = line.split(": ", 1)[1] if ": " in line else line
        notes[n] = re.findall(r"[A-Za-z0-9]+", body.lower())
    assert set(notes) == set(range(1, 25))

    # N01 is the source-selected photo-caption operand in the existing N23 chain.
    n01 = notes[1]
    assert len(n01) == 11

    eligible = []
    for i in range(len(n01) - 2):
        window = n01[i:i + 3]
        selectors = tuple(lower_if_even(lowbit(w)) for w in window)
        if all(1 <= s <= 24 for s in selectors):
            token = "".join(notes[s][0][0].upper() for s in selectors)
            eligible.append((i + 1, selectors, token))

    # The sole in-range window is the boundary window crossing N01 positions 5-7.
    assert len(eligible) == 1
    assert eligible[0][0] == 5
    assert eligible[0][1] == (5, 7, 11)
    assert len(eligible[0][2]) == 3
    final_margin = [notes[s][-1] for s in (5, 7, 11)]
    assert len(final_margin) == 3

    print({
        "source_pin": "PASS",
        "target_or_nonce_read": False,
        "operand": "N01 caption after descriptive label",
        "word_count": len(n01),
        "only_eligible_window_start": eligible[0][0],
        "selected_notes": [5, 7, 11],
        "emitted_token_length": len(eligible[0][2]),
        "final_margin_word_count": len(final_margin),
        "final_K08_phrase_emitted": False,
    })


if __name__ == "__main__":
    main()
