#!/usr/bin/env python3
"""Source-pinned K08 terminal test for N23-selected final margin words.

The source-only N23 landmark program fixes N02/N06/N03/N01 using the explicit
finality marker, with N02/N06/N03/N04 as the sentence-final-coreference control.
N23 itself says the wording was in its margin and refers to the words finally
put on the envelope. This test therefore takes exactly the FINAL normalized word
of each selected note, in selector order, as one complete terminal output.

It also computes the established HEAD/TAILBIT/LEN channels on the selected
edge words as source-only structural diagnostics. Candidate wording and K08
component bytes are never printed.
"""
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
PLANTED_PRIMARY_SLOT = "989e57414f1927bb81d61b7210c0aea52ad9f713dd960c723885474ad241e652"

WORD_RE = re.compile(r"[A-Za-z0-9]+")


def words(text: str) -> list[str]:
    return [w.lower() for w in WORD_RE.findall(text)]


def pack_lsb(bits: list[int]) -> int:
    return sum((bit & 1) << i for i, bit in enumerate(bits))


def normalize(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    return " ".join(text.split())


def hmac16(text: str, nonce: bytes) -> bytes:
    return hmac.new(nonce, normalize(text).encode("utf-8"), hashlib.sha256).digest()[:16]


def slot_digest(text: str, nonce: bytes) -> str:
    return hashlib.sha256(hmac16(text, nonce)).hexdigest()


def load_notes(text: str) -> tuple[dict[int, list[str]], dict[int, str]]:
    note_words: dict[int, list[str]] = {}
    note_bodies: dict[int, str] = {}
    for m in re.finditer(r"^N(\d{2}) / \w+ \[censored\]\n([^\n]+)$", text, re.M):
        note_id = int(m.group(1))
        line = m.group(2)
        body = line.split(": ", 1)[1] if ": " in line else line
        note_bodies[note_id] = body
        note_words[note_id] = words(body)
    assert set(note_words) == set(range(1, 25))
    return note_words, note_bodies


def landmark_path(n23_words: list[str], terminal: str) -> tuple[list[str], list[int]]:
    landmarks = ["wording", "margin", "envelope", "words", terminal]
    positions = []
    for token in landmarks:
        hits = [i + 1 for i, word in enumerate(n23_words) if word == token]
        assert len(hits) == 1, (token, hits)
        positions.append(hits[0])
    gaps = [b - a - 1 for a, b in zip(positions, positions[1:])]
    return landmarks, gaps


def channels(edge_words: list[str]) -> dict[str, int]:
    head = pack_lsb([((ord(w[0].upper()) - ord("A") + 1) & 1) for w in edge_words])
    tail = pack_lsb([ord(w[-1].lower()) & 1 for w in edge_words])
    length = pack_lsb([len(w) & 1 for w in edge_words])
    return {"HEAD": head, "TAILBIT": tail, "LEN": length}


def count_parity_destination(channel_values: dict[str, int], note_words: dict[int, list[str]]) -> int | None:
    ordered = [channel_values[name] for name in ("HEAD", "TAILBIT", "LEN")]
    if not all(1 <= note_id <= 24 for note_id in ordered):
        return None
    return pack_lsb([len(note_words[note_id]) & 1 for note_id in ordered])


def main() -> None:
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("resources")
    crew_path = root / "evidence" / "crew" / "noticeboard-and-desk-notes.txt"
    route_path = root / "evidence" / "recovery-routing.json"
    acceptance_path = root / "acceptance.json"

    crew_raw = crew_path.read_bytes()
    route_raw = route_path.read_bytes()
    acceptance_raw = acceptance_path.read_bytes()
    assert hashlib.sha256(crew_raw).hexdigest() == CREW_SHA256
    assert hashlib.sha256(route_raw).hexdigest() == ROUTE_SHA256
    assert hashlib.sha256(acceptance_raw).hexdigest() == ACCEPTANCE_SHA256

    note_words, _ = load_notes(crew_raw.decode("utf-8"))
    assert note_words[23] == words(
        "The wording in my margin was never an official slogan. "
        "The envelope only remembers the words I finally put on it."
    )

    _, primary_ids = landmark_path(note_words[23], "finally")
    _, control_ids = landmark_path(note_words[23], "it")
    assert primary_ids == [2, 6, 3, 1]
    assert control_ids == [2, 6, 3, 4]

    primary_edges = [note_words[n][-1] for n in primary_ids]
    control_edges = [note_words[n][-1] for n in control_ids]
    primary_first_edges = [note_words[n][0] for n in primary_ids]
    control_first_edges = [note_words[n][0] for n in control_ids]

    # Structural diagnostics under operators already present in the K08 source program.
    primary_channels = channels(primary_edges)
    control_channels = channels(control_edges)
    primary_first_channels = channels(primary_first_edges)
    control_first_channels = channels(control_first_edges)
    assert primary_channels == {"HEAD": 6, "TAILBIT": 13, "LEN": 15}
    assert control_channels == {"HEAD": 14, "TAILBIT": 5, "LEN": 7}
    assert primary_first_channels == {"HEAD": 5, "TAILBIT": 15, "LEN": 11}
    assert control_first_channels == {"HEAD": 13, "TAILBIT": 7, "LEN": 11}

    # Reuse the already-established selected-note word-count parity transform.
    # Among the exact 2 landmark terminals x 2 margin polarities, only the
    # source-literal explicit-finality + final-edge branch returns a nonzero
    # note destination, and it closes back to the branch's terminal N01.
    parity_destinations = {
        "finally:last": count_parity_destination(primary_channels, note_words),
        "finally:first": count_parity_destination(primary_first_channels, note_words),
        "it:last": count_parity_destination(control_channels, note_words),
        "it:first": count_parity_destination(control_first_channels, note_words),
    }
    assert parity_destinations == {
        "finally:last": 1,
        "finally:first": 0,
        "it:last": 0,
        "it:first": 0,
    }

    # Apply the same edge feature transform one level deeper. Only the
    # explicit-finality/final branch yields the positive consecutive run 3,4,5.
    branch_channels = {
        "finally:last": primary_channels,
        "finally:first": primary_first_channels,
        "it:last": control_channels,
        "it:first": control_first_channels,
    }
    second_stage_channels: dict[str, dict[str, int] | None] = {}
    for name, values in branch_channels.items():
        ids = [values[k] for k in ("HEAD", "TAILBIT", "LEN")]
        if not all(1 <= note_id <= 24 for note_id in ids):
            second_stage_channels[name] = None
            continue
        edge = -1 if name.endswith(":last") else 0
        second_stage_channels[name] = channels([note_words[n][edge] for n in ids])

    assert second_stage_channels == {
        "finally:last": {"HEAD": 3, "TAILBIT": 4, "LEN": 5},
        "finally:first": {"HEAD": 4, "TAILBIT": 1, "LEN": 3},
        "it:last": {"HEAD": 7, "TAILBIT": 6, "LEN": 0},
        "it:first": {"HEAD": 5, "TAILBIT": 0, "LEN": 2},
    }

    # The independently calibrated First/Second ordinal operation already
    # fixed N01 positions 1,2. The new 3,4,5 run extends the same exact
    # positional emitter contiguously to positions 1..5.
    assert hashlib.sha256(" ".join(note_words[1][:2]).encode()).hexdigest() == (
        "556713372501bc1d2a113beaf1fe4fe921267d5cd0c9655b2386ec536a6bffa0"
    )
    assert [1, 2] + list(second_stage_channels["finally:last"].values()) == [1, 2, 3, 4, 5]
    n01_prefix5_sha = hashlib.sha256(" ".join(note_words[1][:5]).encode()).hexdigest()
    assert n01_prefix5_sha == "43634f3c443249e614560a7105b150303bc7538c4f1c2465e3dcb64d5e463239"

    route = json.loads(route_raw)
    acceptance = json.loads(acceptance_raw)
    nonce = bytes.fromhex(route["K08"]["desk_nonce"])
    target = acceptance["slot_sha256"]["K08"].lower()

    n02 = " ".join(note_words[2])
    assert hmac16(n02, nonce).hex().upper() == N02_HMAC16

    primary_text = " ".join(primary_edges)
    control_text = " ".join(control_edges)
    left_margin_control = " ".join(primary_first_edges)

    primary_slot = slot_digest(primary_text, nonce)
    control_slot = slot_digest(control_text, nonce)
    left_slot = slot_digest(left_margin_control, nonce)

    assert primary_slot == PLANTED_PRIMARY_SLOT
    planted_hits = sum(
        slot == PLANTED_PRIMARY_SLOT for slot in (primary_slot, control_slot, left_slot)
    )
    assert planted_hits == 1

    original_hits = sum(slot == target for slot in (primary_slot, control_slot))
    assert original_hits == 0

    print({
        "source_pins": "PASS",
        "primary_landmark_gaps": primary_ids,
        "coreference_control_gaps": control_ids,
        "primary_final_edge_word_count": len(primary_edges),
        "primary_final_edge_channels": primary_channels,
        "coreference_final_edge_channels": control_channels,
        "left_margin_control_channels": primary_first_channels,
        "count_parity_destinations": parity_destinations,
        "explicit_final_edge_closes_to_primary_terminal_n01": True,
        "second_stage_edge_channels": second_stage_channels,
        "explicit_final_edge_extends_n01_ordinals_to_1_through_5": True,
        "n01_first_five_words_sha256": n01_prefix5_sha,
        "historical_n02_hmac16_fixture": "PASS",
        "planted_complete_output_hits": planted_hits,
        "complete_original_outputs_tested": 2,
        "original_k08_hits": original_hits,
        "candidate_wording_printed": False,
    })


if __name__ == "__main__":
    main()
