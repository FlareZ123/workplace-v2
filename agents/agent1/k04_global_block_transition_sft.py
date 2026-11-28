#!/usr/bin/env python3
"""Test one global 128-bit GF(2)-linear/affine transition over printer payload blocks.

Reads only the retained spool reconstruction, K04 routing mask, and acceptance
commitment. It never changes the candidate or verifier and never prints candidate
payload bytes.
"""
from __future__ import annotations

from datetime import datetime, timedelta
from pathlib import Path
import hashlib
import json
import re

WIDTH = 128
MASK = (1 << WIDTH) - 1


def gf2_fit_map(inputs: list[int], outputs: list[int], width: int) -> list[int]:
    """Fit y = XOR(B[i] for each set input bit i), requiring a unique square fit."""
    if len(inputs) != width or len(outputs) != width:
        raise ValueError(f"need exactly {width} input/output rows")
    aug = [(x & ((1 << width) - 1), y & MASK) for x, y in zip(inputs, outputs)]
    rank = 0
    for col in range(width):
        pivot = next((i for i in range(rank, width) if (aug[i][0] >> col) & 1), None)
        if pivot is None:
            continue
        aug[rank], aug[pivot] = aug[pivot], aug[rank]
        px, py = aug[rank]
        for i in range(width):
            if i != rank and ((aug[i][0] >> col) & 1):
                aug[i] = (aug[i][0] ^ px, aug[i][1] ^ py)
        rank += 1
    if rank != width:
        raise ValueError(f"input matrix rank {rank}/{width}; transition not unique")
    return [aug[i][1] for i in range(width)]


def apply_map(images: list[int], state: int) -> int:
    out = 0
    while state:
        bit = state & -state
        out ^= images[bit.bit_length() - 1]
        state ^= bit
    return out


def matrix_rows_from_images(images: list[int], width: int) -> list[int]:
    return [
        sum(1 << inbit for inbit, image in enumerate(images) if (image >> outbit) & 1)
        for outbit in range(width)
    ]


def gf2_rank(rows: list[int], width: int) -> int:
    work = rows[:]
    rank = 0
    for col in range(width):
        pivot = next((i for i in range(rank, len(work)) if (work[i] >> col) & 1), None)
        if pivot is None:
            continue
        work[rank], work[pivot] = work[pivot], work[rank]
        p = work[rank]
        for i in range(rank + 1, len(work)):
            if (work[i] >> col) & 1:
                work[i] ^= p
        rank += 1
    return rank


def gf2_nullspace(rows: list[int], width: int) -> list[int]:
    work = rows[:]
    pivots: list[int] = []
    rank = 0
    for col in range(width):
        pivot = next((i for i in range(rank, len(work)) if (work[i] >> col) & 1), None)
        if pivot is None:
            continue
        work[rank], work[pivot] = work[pivot], work[rank]
        p = work[rank]
        for i in range(len(work)):
            if i != rank and ((work[i] >> col) & 1):
                work[i] ^= p
        pivots.append(col)
        rank += 1
    free = [col for col in range(width) if col not in pivots]
    basis = []
    for free_col in free:
        vector = 1 << free_col
        for row_index, pivot_col in enumerate(pivots):
            if (work[row_index] >> free_col) & 1:
                vector |= 1 << pivot_col
        basis.append(vector)
    return basis


def transpose_rows(rows: list[int], width: int) -> list[int]:
    return [
        sum(((rows[outbit] >> inbit) & 1) << outbit for outbit in range(width))
        for inbit in range(width)
    ]


def commitment_hit(coupon: int, route_mask: bytes, target_hex: str) -> bool:
    raw = coupon.to_bytes(16, "big")
    component = bytes(a ^ b for a, b in zip(raw, route_mask))
    return hashlib.sha256(component).hexdigest() == target_hex


def synthetic_controls() -> None:
    inputs = [1 << i for i in range(WIDTH)]
    outputs = [1 << ((i + 1) % WIDTH) for i in range(WIDTH)]
    images = gf2_fit_map(inputs, outputs, WIDTH)
    assert all(apply_map(images, x) == y for x, y in zip(inputs, outputs))

    constant = int("0123456789ABCDEFFEDCBA9876543210", 16)
    affine_inputs = [1 << i for i in range(WIDTH)] + [0]
    affine_outputs = [
        (1 << ((i + 1) % WIDTH)) ^ constant for i in range(WIDTH)
    ] + [constant]
    augmented = [x | (1 << WIDTH) for x in affine_inputs]
    affine_images = gf2_fit_map(augmented, affine_outputs, WIDTH + 1)
    assert all(
        apply_map(affine_images, x | (1 << WIDTH)) == y
        for x, y in zip(affine_inputs, affine_outputs)
    )


def main() -> None:
    repo_root = Path(__file__).resolve().parents[2]
    data_root = repo_root / "resources"
    if not data_root.exists():
        data_root = repo_root

    spool_path = data_root / "evidence/print/spool-reconstruction.log"
    route_path = data_root / "evidence/recovery-routing.json"
    acceptance_path = data_root / "acceptance.json"

    row_re = re.compile(
        r"^(\S+) JOB=(\S+) ATTEMPT=(\d+) STATE=(\S+) CLASS=(\S+) "
        r"PAYLOAD=([0-9A-F]{32}) DEST=(\S+)$"
    )
    rows = []
    for line in spool_path.read_text(encoding="utf-8").splitlines():
        match = row_re.match(line)
        if not match:
            continue
        ts, job, attempt, state, cls, payload_hex, dest = match.groups()
        rows.append(
            {
                "ts": ts,
                "job": job,
                "attempt": int(attempt),
                "state": state,
                "cls": cls,
                "dest": dest,
                "value": int(payload_hex, 16),
            }
        )
    if len(rows) != 133:
        raise SystemExit(f"expected 133 complete 16-byte rows, found {len(rows)}")

    ordinary = rows[:128]
    if not all(r["attempt"] == 1 and r["state"] == "ACK" for r in ordinary):
        raise SystemExit("first 128 rows are not the expected ordinary ACK observations")
    times = [datetime.fromisoformat(r["ts"].replace("Z", "+00:00")) for r in ordinary]
    if any(times[i + 1] - times[i] != timedelta(minutes=5) for i in range(127)):
        raise SystemExit("ordinary rows are not a consecutive five-minute chronology")

    specials = sorted(rows[128:], key=lambda r: r["ts"])
    expected = [
        ("PS-261003-0417", "REQUESTED", 1),
        ("PS-261003-0417", "ACK", 2),
        ("PS-261003-0417", "REQUESTED", 3),
        ("PS-261003-0448", "ACK", 1),
        ("PS-261003-0420", "ACK", 2),
    ]
    observed = [(r["job"], r["state"], r["attempt"]) for r in specials]
    if observed != expected:
        raise SystemExit(f"unexpected exceptional chronology: {observed}")

    sequence = ordinary + specials
    route = json.loads(route_path.read_text(encoding="utf-8"))
    acceptance = json.loads(acceptance_path.read_text(encoding="utf-8"))
    route_mask = bytes.fromhex(route["K04"]["masked_component"])
    target = acceptance["slot_sha256"]["K04"]

    synthetic_controls()

    # 128 ordinary transitions: the final fitted output is REQUESTED1.
    linear_images = gf2_fit_map(
        [r["value"] for r in sequence[:128]],
        [r["value"] for r in sequence[1:129]],
        WIDTH,
    )
    state = sequence[128]["value"]
    linear_predictions = []
    for _ in range(4):
        state = apply_map(linear_images, state)
        linear_predictions.append(state)
    linear_matches = sum(
        prediction == sequence[index]["value"]
        for index, prediction in zip(range(129, 133), linear_predictions)
    )
    predicted_ack2_hit = commitment_hit(linear_predictions[0], route_mask, target)

    transition_rows = matrix_rows_from_images(linear_images, WIDTH)
    transition_rank = gf2_rank(transition_rows, WIDTH)
    right_null = gf2_nullspace(transition_rows, WIDTH)
    left_null = gf2_nullspace(transpose_rows(transition_rows, WIDTH), WIDTH)
    right_null_hits = sum(commitment_hit(v, route_mask, target) for v in right_null)
    left_null_hits = sum(commitment_hit(v, route_mask, target) for v in left_null)

    # The affine fit uses ACK2 as calibration; only the following 3 rows are held out.
    affine_inputs = [r["value"] | (1 << WIDTH) for r in sequence[:129]]
    affine_outputs = [r["value"] for r in sequence[1:130]]
    affine_images = gf2_fit_map(affine_inputs, affine_outputs, WIDTH + 1)
    affine_offset = affine_images[WIDTH]
    state = sequence[129]["value"]
    affine_matches = 0
    for index in range(130, 133):
        state = apply_map(affine_images, state | (1 << WIDTH))
        affine_matches += state == sequence[index]["value"]
    affine_offset_hit = commitment_hit(affine_offset, route_mask, target)

    print("synthetic linear and affine controls: PASS")
    print("source rows: 133 total; 128 ordinary + 5 exceptional")
    print(f"ordinary chronology: {ordinary[0]['ts']} through {ordinary[-1]['ts']}")
    print("exceptional chronology: " + ", ".join(r["ts"] for r in specials))
    print(f"linear fit input rank: 128/{WIDTH}")
    print(f"linear transition rank: {transition_rank}/{WIDTH}")
    print(f"linear right/left nullity: {len(right_null)}/{len(left_null)}")
    print(f"linear heldout exact matches: {linear_matches}/4")
    print(f"linear predicted ACK2 commitment: {'PASS' if predicted_ack2_hit else 'FAIL'}")
    print(f"right/left nullspace candidate commitment hits: {right_null_hits}/{left_null_hits}")
    print(f"affine augmented fit input rank: 129/{WIDTH + 1}")
    print(f"affine heldout exact matches: {affine_matches}/3")
    print(f"affine offset candidate commitment: {'PASS' if affine_offset_hit else 'FAIL'}")

    if predicted_ack2_hit or right_null_hits or left_null_hits or affine_offset_hit:
        raise SystemExit("unexpected K04 commitment hit; preserve candidate privately and review")


if __name__ == "__main__":
    main()
