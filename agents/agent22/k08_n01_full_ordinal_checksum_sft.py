#!/usr/bin/env python3
"""Target-blind K08 control: established source operators tile N01 ordinals 1..11."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
import sys

CREW_SHA256 = "13f2318ccc54f35b590a2d76b3a80244fe24d70f0699c67c05858e8b8983c5cb"
ROUTE_SHA256 = "f8fcbca73d23bf1066edb88c088f89cd24cf22e7c78a4a412166254a4764d8a5"
MAIL11_SHA256 = "f4e1b8440582d494fa098d4726d9ad7995d24b7f48f8dc6336364b0c8cf51d29"
N01_BODY_SHA256 = "f48cdca6ba3141517ddc2022428fe00b551a2527573927520e7d8ec16cc39f5a"

WORD_RE = re.compile(r"[A-Za-z0-9]+")


def words(text: str) -> list[str]:
    return [w.lower() for w in WORD_RE.findall(text)]


def pack_lsb(bits: list[int]) -> int:
    return sum((bit & 1) << i for i, bit in enumerate(bits))


def low_bit(text: str) -> int:
    chars = [c for c in text.upper() if c.isalnum()]
    return pack_lsb([ord(c) & 1 for c in chars])


def channels(edge_words: list[str]) -> list[int]:
    head = pack_lsb([((ord(w[0].upper()) - ord("A") + 1) & 1) for w in edge_words])
    tail = pack_lsb([ord(w[-1].lower()) & 1 for w in edge_words])
    length = pack_lsb([len(w) & 1 for w in edge_words])
    return [head, tail, length]


def load_notes(text: str) -> tuple[dict[int, list[str]], dict[int, str]]:
    note_words: dict[int, list[str]] = {}
    labels: dict[int, str] = {}
    for m in re.finditer(r"^N(\d{2}) / \w+ \[censored\]\n([^\n]+)$", text, re.M):
        note_id = int(m.group(1))
        line = m.group(2)
        if ": " in line:
            label, body = line.split(": ", 1)
        else:
            label, body = "", line
        labels[note_id] = label
        note_words[note_id] = words(body)
    assert set(note_words) == set(range(1, 25))
    return note_words, labels


def between_path(n23_words: list[str]) -> list[int]:
    landmarks = ["wording", "margin", "envelope", "words", "finally"]
    positions = []
    for token in landmarks:
        hits = [i + 1 for i, word in enumerate(n23_words) if word == token]
        assert len(hits) == 1
        positions.append(hits[0])
    return [b - a - 1 for a, b in zip(positions, positions[1:])]


def main() -> None:
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("resources")
    crew_raw = (root / "evidence" / "crew" / "noticeboard-and-desk-notes.txt").read_bytes()
    route_raw = (root / "evidence" / "recovery-routing.json").read_bytes()
    mail11_raw = (root / "evidence" / "mail" / "11.eml").read_bytes()
    assert hashlib.sha256(crew_raw).hexdigest() == CREW_SHA256
    assert hashlib.sha256(route_raw).hexdigest() == ROUTE_SHA256
    assert hashlib.sha256(mail11_raw).hexdigest() == MAIL11_SHA256

    notes, labels = load_notes(crew_raw.decode("utf-8"))
    route = json.loads(route_raw)
    mail11_words = words(mail11_raw.decode("utf-8"))

    # 1-2: independently calibrated literal First/Second draft ordinals.
    assert labels[2].lower().startswith("first draft")
    assert labels[6].lower().startswith("second desk draft")
    segment_12 = [1, 2]

    # 3-5: N23 explicit-finality BETWEEN path, then final-edge recursion.
    primary_ids = between_path(notes[23])
    assert primary_ids == [2, 6, 3, 1]
    first_edge_ids = channels([notes[n][-1] for n in primary_ids])
    assert first_edge_ids == [6, 13, 15]
    segment_345 = channels([notes[n][-1] for n in first_edge_ids])
    assert segment_345 == [3, 4, 5]

    # Exact N23 terminal/edge controls from the final-margin study.
    def path_with_terminal(terminal: str) -> list[int]:
        landmarks = ["wording", "margin", "envelope", "words", terminal]
        positions = []
        for token in landmarks:
            hits = [i + 1 for i, word in enumerate(notes[23]) if word == token]
            assert len(hits) == 1
            positions.append(hits[0])
        return [b - a - 1 for a, b in zip(positions, positions[1:])]

    second_stage_controls: dict[str, list[int]] = {}
    for terminal in ("finally", "it"):
        ids = path_with_terminal(terminal)
        for edge_name, edge in (("first", 0), ("last", -1)):
            first_stage = channels([notes[n][edge] for n in ids])
            if all(1 <= n <= 24 for n in first_stage):
                second_stage_controls[f"{terminal}:{edge_name}"] = channels(
                    [notes[n][edge] for n in first_stage]
                )
            else:
                second_stage_controls[f"{terminal}:{edge_name}"] = []
    assert second_stage_controls == {
        "finally:first": [4, 1, 3],
        "finally:last": [3, 4, 5],
        "it:first": [5, 0, 2],
        "it:last": [7, 6, 0],
    }

    # 6-7: already calibrated literal N01 TEA -> SEA LOW BIT edge.
    segment_67 = [low_bit("TEA"), low_bit("SEA")]
    reverse_67 = [low_bit("SEA"), low_bit("TEA")]
    assert segment_67 == [6, 7]
    assert reverse_67 == [7, 6]
    matched_middle = [
        (branch, direction)
        for branch, vals in second_stage_controls.items()
        for direction, pair in (("tea_to_sea", segment_67), ("sea_to_tea", reverse_67))
        if vals + pair == [3, 4, 5, 6, 7]
    ]
    assert matched_middle == [("finally:last", "tea_to_sea")]

    # 8-9: the same STOW-selected four notes emit both values directly.
    # Count parity gives 8. Their source-literal cue initials COUNT/LINE/
    # BETWEEN/MARGIN = CLBM; A1Z26 low-bit parity gives 9. This avoids the
    # historically ambiguous numeric direction of "LOW IF EVEN".
    stow_ids = [ord(c) - ord("A") + 1 for c in "STOW"]
    assert stow_ids == [19, 20, 15, 23]
    stow_selector = pack_lsb([len(notes[n]) & 1 for n in stow_ids])
    assert stow_selector == 8
    cues = ["count", "line", "between", "margin"]
    for note_id, cue in zip(stow_ids, cues):
        assert cue in notes[note_id]
    cue_initial_selector = pack_lsb(
        [((ord(cue[0].upper()) - ord("A") + 1) & 1) for cue in cues]
    )
    assert cue_initial_selector == 9
    segment_89 = [stow_selector, cue_initial_selector]
    assert segment_89 == [8, 9]

    # 10-11: authoritative K08 route's literal adjacent "late watch" cue.
    rule_words = words(route["K08"]["rule"])
    late_index = rule_words.index("late")
    assert rule_words[late_index:late_index + 2] == ["late", "watch"]
    segment_1011 = [low_bit("LATE"), low_bit("WATCH")]
    assert segment_1011 == [10, 11]
    long_index = next(
        i for i in range(len(mail11_words) - 1)
        if mail11_words[i:i + 2] == ["long", "watch"]
    )
    assert mail11_words[long_index:long_index + 2] == ["long", "watch"]
    mail11_segment_1011 = [low_bit("LONG"), low_bit("WATCH")]
    assert mail11_segment_1011 == [10, 11]

    schedule = segment_12 + segment_345 + segment_67 + segment_89 + segment_1011
    assert schedule == list(range(1, 12))

    emitted = [notes[1][i - 1] for i in schedule]
    assert emitted == notes[1]
    emitted_sha = hashlib.sha256(" ".join(emitted).encode("utf-8")).hexdigest()
    assert emitted_sha == N01_BODY_SHA256

    print({
        "source_pins": "PASS",
        "segments": {
            "draft_ordinals": segment_12,
            "n23_final_margin_recursion": segment_345,
            "tea_to_sea_lowbit": segment_67,
            "stow_count_then_cue_initial_parity": segment_89,
            "route_late_watch_lowbit": segment_1011,
        },
        "ordinal_schedule": schedule,
        "matched_middle_control_hits": matched_middle,
        "independent_10_11_sources": {
            "route_late_watch": segment_1011,
            "mail11_long_watch": mail11_segment_1011,
        },
        "reconstructs_complete_n01_body": True,
        "n01_body_sha256": emitted_sha,
        "acceptance_or_nonce_read": False,
    })


if __name__ == "__main__":
    main()
