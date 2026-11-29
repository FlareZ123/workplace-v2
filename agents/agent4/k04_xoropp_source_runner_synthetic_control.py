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
from agents.agent37.k04_xoropp_samebucket_collision_sft import WITNESSES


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
                    (0, first, later, 12000, extra, 0)
                )
                middle = tuple(ys[2:4])
                assert status == 'sat' and middle in candidates and middle in joint
                assert model_count >= 1 and replay_states >= 1

                # The critical regression: the same complete coupon remains
                # in the commitment candidate set when the later holdout fails.
                poisoned = (later[0] ^ 1, later[1] ^ 1)
                all_candidates, joint_candidates, replay_count = reduce_states(
                    [state], poisoned, extra, 0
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

    # Cross-state acceptance-first and selected-position controls. The two
    # public synthetic witnesses collide on the complete first packet and
    # the same P12 bucket, but have different middle and later packets.
    # The "later" packet is deliberately taken from the OTHER state, so the
    # target-bearing state's coupon must remain a commitment-only candidate.
    first_values = [stream(*state, 38) for state in WITNESSES]
    assert first_values[0][:2] == first_values[1][:2]
    assert first_values[0][2:4] != first_values[1][2:4]
    cross_state_cases = poisoned_cases = commitment_only_hits = 0
    fixed_immediate_misses = 0

    def committed(items, target, endian, order):
        return {
            item for item in items
            if hashlib.sha256(bytes(
                x ^ m for x, m in zip(pack(item, endian, order), synthetic_mask)
            )).digest() == target
        }

    for endian in ('big', 'little'):
        for order in ('ab', 'ba'):
            for actual_index in (0, 1):
                other_index = 1 - actual_index
                for selected_gap in range(9):
                    selected = tuple(
                        first_values[actual_index][2 + 2 * selected_gap:
                                                   4 + 2 * selected_gap]
                    )
                    target = hashlib.sha256(bytes(
                        x ^ m for x, m in zip(
                            pack(selected, endian, order), synthetic_mask
                        )
                    )).digest()
                    for later_gap in range(9):
                        later_start = 4 + 2 * (selected_gap + later_gap)
                        later = tuple(first_values[other_index][later_start:
                                                                 later_start + 2])
                        candidates, later_candidates, replay_states = reduce_states(
                            list(WITNESSES), later, later_gap, selected_gap
                        )
                        hits = committed(candidates, target, endian, order)
                        joint = committed(later_candidates, target, endian, order)
                        assert hits == {selected}
                        assert not joint
                        assert replay_states >= 1
                        cross_state_cases += 1
                        commitment_only_hits += 1
                        fixed_immediate_misses += int(selected_gap > 0)

                        # Poisoning the later packet must not remove the same
                        # complete coupon from the original-commitment set.
                        poisoned = (later[0] ^ 1, later[1])
                        poisoned_candidates, poisoned_later, poisoned_replays = reduce_states(
                            list(WITNESSES), poisoned, later_gap, selected_gap
                        )
                        assert selected in poisoned_candidates
                        assert not poisoned_later and poisoned_replays == 0
                        assert committed(
                            poisoned_candidates, target, endian, order
                        ) == {selected}
                        poisoned_cases += 1

    # One solver-backed end-to-end control exercises the new branch_job
    # argument, not only the reducer in isolation: the second witness supplies
    # REQUESTED3 after the first witness's selected coupon at pre-gap 8.
    bucket_index = sum(
        ((WITNESSES[0][0] >> pos) & 1) << j
        for j, pos in enumerate(POSITIONS)
    )
    first = tuple(first_values[0][:2])
    later = tuple(first_values[1][20:22])
    status, branch_candidates, branch_later, model_count, terminal, replay_states = branch_job(
        (bucket_index, first, later, 12000, 0, 8)
    )
    selected = tuple(first_values[0][18:20])
    assert status == 'sat' and selected in branch_candidates
    assert selected not in branch_later
    assert model_count >= 2 and replay_states >= 1

    assert cross_state_cases == 648
    assert commitment_only_hits == 648
    assert poisoned_cases == 648
    assert fixed_immediate_misses == 576
    print({
        'synthetic_first_pair_replay_controls': '8/8 PASS',
        'commitment_candidate_retention_under_failed_later_holdout': '8/8 PASS',
        'cross_state_selected_gap_and_later_gap_controls': '648/648 PASS',
        'poisoned_later_holdout_candidate_retention': '648/648 PASS',
        'solver_backed_preselected_gap_branch_job': '1/1 PASS',
        'commitment_hits_without_later_replay': commitment_only_hits,
        'cases_lost_by_forced_immediate_y2_y3_selection': fixed_immediate_misses,
        'selected_whole_packet_positions': 'y2/y3 through y18/y19',
        'external_state_bits': 0,
        'historical_source_used': False,
        'actual_coupon_claimed': False,
    })


if __name__ == '__main__':
    run()
