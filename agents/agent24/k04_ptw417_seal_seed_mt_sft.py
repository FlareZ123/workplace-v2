#!/usr/bin/env python3
"""Bounded source-only falsifier for a PTW-417 -> PS-0417 MT19937 seed.

Run from the repository root:
    python agents/agent24/k04_ptw417_seal_seed_mt_sft.py resources

This does not read the K04 route mask, acceptance commitments, candidate, or
verifier. It compares a source-derived 128-bit seed hypothesis with the 132
intact original printer packets under Agent 4's conditional p951 chronology.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "agents" / "agent4"))
import k04_mt_full_state_gf2 as mt_model  # noqa: E402

MASK = 0xFFFFFFFF
RECEIPTS_SHA256 = "c00944558636fbcc7e91b81e8e838ffd13fcd5a30d121b41951888766a8a0e32"


class MT19937:
    """Reference MT19937 initialized with init_by_array and 32-bit key words."""

    def __init__(self, key: list[int]) -> None:
        if not key:
            raise ValueError("MT19937 init_by_array requires a nonempty key")
        state = [0] * 624
        state[0] = 19650218
        for i in range(1, 624):
            state[i] = (
                1812433253 * (state[i - 1] ^ (state[i - 1] >> 30)) + i
            ) & MASK

        i, j = 1, 0
        for _ in range(max(624, len(key))):
            state[i] = (
                (state[i] ^ ((state[i - 1] ^ (state[i - 1] >> 30)) * 1664525))
                + key[j] + j
            ) & MASK
            i += 1
            j += 1
            if i >= 624:
                state[0] = state[623]
                i = 1
            if j >= len(key):
                j = 0

        for _ in range(623):
            state[i] = (
                (state[i] ^ ((state[i - 1] ^ (state[i - 1] >> 30)) * 1566083941))
                - i
            ) & MASK
            i += 1
            if i >= 624:
                state[0] = state[623]
                i = 1

        state[0] = 0x80000000
        self.state = state
        self.index = 624

    def next_u32(self) -> int:
        if self.index >= 624:
            for i in range(624):
                y = (self.state[i] & 0x80000000) | (
                    self.state[(i + 1) % 624] & 0x7FFFFFFF
                )
                self.state[i] = (
                    self.state[(i + 397) % 624]
                    ^ (y >> 1)
                    ^ (0x9908B0DF if y & 1 else 0)
                ) & MASK
            self.index = 0

        y = self.state[self.index]
        self.index += 1
        y ^= y >> 11
        y ^= (y << 7) & 0x9D2C5680
        y ^= (y << 15) & 0xEFC60000
        y ^= y >> 18
        return y & MASK


def load_seed_words(receipts_path: Path) -> tuple[list[int], dict[str, int]]:
    latest: dict[str, dict] = {}
    for line in receipts_path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        record = json.loads(line)
        bay = record.get("bay")
        if (
            record.get("permit") != "PTW-417"
            or bay not in {"A", "B", "C", "D"}
            or record.get("state") != "CLOSED"
            or record.get("fitment") != "AS_LEFT"
            or record.get("signed") is not True
            or record.get("asset") != f"seal-rack/{bay}"
        ):
            continue
        if bay not in latest or int(record["revision"]) > int(latest[bay]["revision"]):
            latest[bay] = record

    if set(latest) != {"A", "B", "C", "D"}:
        raise RuntimeError(f"expected four signed as-left bays; got {sorted(latest)}")

    revisions = {bay: int(latest[bay]["revision"]) for bay in "BDAC"}
    if any(revision != 2 for revision in revisions.values()):
        raise RuntimeError(f"unexpected latest signed revisions: {revisions}")

    # MAIL-04's signed witness walk, not cabinet lettering.
    order = ("B", "D", "A", "C")
    words = [
        int(latest[bay]["serial"].removeprefix("SG-"), 16)
        for bay in order
    ]
    return words, revisions


def main() -> None:
    resources = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "resources"
    evidence = resources / "evidence"
    spool_path = evidence / "print" / "spool-reconstruction.log"
    receipts_path = evidence / "maintenance" / "seal-receipts.jsonl"

    spool_bytes = spool_path.read_bytes()
    receipts_bytes = receipts_path.read_bytes()
    if hashlib.sha256(spool_bytes).hexdigest() != mt_model.SP_SHA:
        raise RuntimeError("printer spool source pin mismatch")
    if hashlib.sha256(receipts_bytes).hexdigest() != RECEIPTS_SHA256:
        raise RuntimeError("PTW-417 receipt source pin mismatch")

    payloads = [
        bytes.fromhex(value.decode("ascii"))
        for value in re.findall(rb"PAYLOAD=([A-F0-9]{32})", spool_bytes)
    ]
    starts = mt_model.STARTS
    if len(payloads) != 133 or len(starts) != 133 or starts[129] != 951:
        raise RuntimeError("unexpected printer row count or p951 stage map")

    seed_words, revisions = load_seed_words(receipts_path)
    print("selected_signed_revisions:", revisions)
    print("seed_word_count:", len(seed_words), "witness_order: B,D,A,C")

    # Check the implementation against CPython's standard MT19937 integer seed.
    import random
    probe_key = [0x12345678, 0x9ABCDEF0, 0x13579BDF, 0x2468ACE0]
    probe_seed = sum(word << (32 * i) for i, word in enumerate(probe_key))
    ours = MT19937(probe_key)
    theirs = random.Random(probe_seed)
    if [ours.next_u32() for _ in range(16)] != [
        theirs.getrandbits(32) for _ in range(16)
    ]:
        raise RuntimeError("MT19937 init_by_array self-check failed")

    variants = (
        ("witness-order-words", seed_words),
        ("big-endian-integer-words", list(reversed(seed_words))),
    )
    for seed_label, key in variants:
        generator = MT19937(key)
        outputs = [generator.next_u32() for _ in range(max(starts) + 4)]
        for byteorder in ("little", "big"):
            exact_packets = 0
            equal_bytes = 0
            for row, (payload, first) in enumerate(zip(payloads, starts)):
                if row == 129:  # selected ACK2 is not an intact control
                    continue
                predicted = b"".join(
                    outputs[first + i].to_bytes(4, byteorder)
                    for i in range(4)
                )
                exact_packets += predicted == payload
                equal_bytes += sum(a == b for a, b in zip(predicted, payload))

            # Also test a fresh per-job generator against the selected ACK2.
            fresh = MT19937(key)
            per_job = b"".join(
                fresh.next_u32().to_bytes(4, byteorder) for _ in range(4)
            )
            print({
                "seed_interpretation": seed_label,
                "output_byteorder": byteorder,
                "intact_exact_packets": f"{exact_packets}/132",
                "equal_bytes": f"{equal_bytes}/2112",
                "fresh_job_exact_ACK2": per_job == payloads[129],
            })


if __name__ == "__main__":
    main()
