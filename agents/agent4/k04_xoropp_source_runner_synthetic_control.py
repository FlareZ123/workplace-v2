#!/usr/bin/env python3
"""Source-free regression: original commitment candidates survive a failed holdout."""
from __future__ import annotations
import hashlib
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from agents.agent4.k04_xoropp_zero_witness_source_local import (
    branch_job, pack, reduce_states, unpack
)
from agents.agent4.k04_xoropp_zero_witness_synthetic import POSITIONS
from agents.agent27.k04_xoropp_sparse12_gap_synthetic import stream


def run() -> None:
    rng = random.Random(20261128 ^ 1741)
    banned = sum(1 << p for p in POSITIONS)
    a = rng.getrandbits(64) & (~banned & ((1 << 64) - 1))
    b = rng.getrandbits(64)
    state = (a, b)
    ys = stream(a, b, 8)
    synthetic_mask = rng.randbytes(16)
    passed = 0

    for extra in (0, 1):
        for endian in ('big', 'little'):
            for order in ('ab', 'ba'):
                first_bytes = pack(tuple(ys[:2]), endian, order)
                later_words = tuple(ys[4 + 2 * extra:6 + 2 * extra])
                later_bytes = pack(later_words, endian, order)
                first = unpack(first_bytes, endian, order)
                later = unpack(later_bytes, endian, order)
                assert first == tuple(ys[:2])
                assert later == later_words

                # End-to-end SAT control: the planted state and later holdout
                # both replay, and its complete middle coupon is retained.
                status, candidates, joint, model_count, terminal, replay_states = branch_job(
                    (0, first, later, 12000, extra)
                )
                middle = tuple(ys[2:4])
                assert status == 'sat' and middle in candidates and middle in joint
                assert model_count >= 1 and replay_states >= 1

                # The critical regression: the same complete coupon remains
                # in the commitment candidate set when the later holdout fails.
                poisoned = (later[0] ^ 1, later[1] ^ 1)
                all_candidates, joint_candidates, replay_count = reduce_states(
                    [state], poisoned, extra
                )
                assert middle in all_candidates
                assert middle not in joint_candidates and replay_count == 0
                coupon = pack(middle, endian, order)
                candidate = bytes(x ^ m for x, m in zip(coupon, synthetic_mask))
                target = hashlib.sha256(candidate).hexdigest()
                commitment_hits = sum(
                    hashlib.sha256(bytes(x ^ m for x, m in zip(
                        pack(item, endian, order), synthetic_mask
                    ))).hexdigest() == target
                    for item in all_candidates
                )
                joint_hits = sum(
                    hashlib.sha256(bytes(x ^ m for x, m in zip(
                        pack(item, endian, order), synthetic_mask
                    ))).hexdigest() == target
                    for item in joint_candidates
                )
                assert commitment_hits == 1 and joint_hits == 0
                passed += 2

    assert passed == 16
    print({
        'synthetic_first_pair_replay_controls': '8/8 PASS',
        'commitment_candidate_retention_under_failed_later_holdout': '8/8 PASS',
        'external_state_bits': 0,
        'historical_source_used': False,
        'actual_coupon_claimed': False,
    })


if __name__ == '__main__':
    run()
