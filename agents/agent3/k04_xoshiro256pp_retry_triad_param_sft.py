#!/usr/bin/env python3
"""Synthetic-only validation of the xoshiro256++ retry-triad erasure reduction.

This checks the algebraic parameterization; it does not solve the nonlinear
system and does not read any H-17 historical payload, mask, nonce, or target.
"""
from __future__ import annotations

import random

MASK = (1 << 64) - 1


def rotl(x: int, k: int) -> int:
    return ((x << k) | (x >> (64 - k))) & MASK


def rotr(x: int, k: int) -> int:
    return ((x >> k) | (x << (64 - k))) & MASK


def transition(state: tuple[int, int, int, int]) -> tuple[int, int, int, int]:
    s0, s1, s2, s3 = state
    t = (s1 << 17) & MASK
    s2 ^= s0
    s3 ^= s1
    s1 ^= s2
    s0 ^= s3
    s2 ^= t
    s3 = rotl(s3, 45)
    return s0 & MASK, s1 & MASK, s2 & MASK, s3 & MASK


def output(state: tuple[int, int, int, int]) -> int:
    s0, _s1, _s2, s3 = state
    return (rotl((s0 + s3) & MASK, 23) + s0) & MASK


def derive_state_from_left_pair(
    y0: int, y1: int, q1: int, c0: int
) -> tuple[int, int, int, int]:
    """Parameterize S0 from observed y0,y1 and free words q1=s0_1,c0=s2_0."""
    d1 = (rotr((y1 - q1) & MASK, 23) - q1) & MASK
    u0 = rotr(d1, 45)
    q0 = q1 ^ u0
    d0 = (rotr((y0 - q0) & MASK, 23) - q0) & MASK
    b0 = d0 ^ u0
    return q0 & MASK, b0 & MASK, c0 & MASK, d0 & MASK


def advance(state: tuple[int, int, int, int], n: int) -> tuple[int, int, int, int]:
    for _ in range(n):
        state = transition(state)
    return state


def verify_one(seed: int) -> tuple[bool, bool, bool]:
    rng = random.Random(seed)
    planted = tuple(rng.getrandbits(64) for _ in range(4))
    if planted == (0, 0, 0, 0):
        raise AssertionError("unexpected all-zero state")

    states = [planted]
    ys: list[int] = []
    for _ in range(6):
        ys.append(output(states[-1]))
        states.append(transition(states[-1]))

    # In the planted control only, the true q1 and c0 are supplied to the
    # parameterization. A real solver must recover these from the right pair.
    recovered = derive_state_from_left_pair(ys[0], ys[1], states[1][0], planted[2])
    right_pair_ok = (
        output(advance(recovered, 4)) == ys[4]
        and output(advance(recovered, 5)) == ys[5]
    )
    middle_pair_ok = (
        output(advance(recovered, 2)) == ys[2]
        and output(advance(recovered, 3)) == ys[3]
    )
    return recovered == planted, right_pair_ok, middle_pair_ok


def poisoned_planted_state_passes(seed: int, flank_index: int) -> bool:
    rng = random.Random(seed)
    planted = tuple(rng.getrandbits(64) for _ in range(4))
    states = [planted]
    ys: list[int] = []
    for _ in range(6):
        ys.append(output(states[-1]))
        states.append(transition(states[-1]))

    # Flip a deterministic but varying bit in one observed flank word.
    bit = (seed * 13 + flank_index * 7) % 64
    ys[flank_index] ^= 1 << bit
    recovered = derive_state_from_left_pair(ys[0], ys[1], states[1][0], planted[2])
    return (
        output(advance(recovered, 4)) == ys[4]
        and output(advance(recovered, 5)) == ys[5]
    )


def main() -> None:
    trials = 100
    results = [verify_one(seed) for seed in range(trials)]
    planted_state_hits = sum(x[0] for x in results)
    right_pair_hits = sum(x[1] for x in results)
    middle_pair_reproductions = sum(x[2] for x in results)

    poison_passes = sum(
        poisoned_planted_state_passes(seed, flank_index)
        for seed in range(trials)
        for flank_index in (0, 1, 4, 5)
    )

    print(f"synthetic_states={trials}")
    print(f"left_pair_state_reconstruction={planted_state_hits}/{trials}")
    print(f"right_pair_constraint_matches={right_pair_hits}/{trials}")
    print(f"withheld_middle_pair_reproduction_from_planted_parameters={middle_pair_reproductions}/{trials}")
    print(f"poisoned_flank_planted_state_passes={poison_passes}/{trials * 4}")
    print("solver_run=false")
    print("historical_inputs_read=false")

    assert planted_state_hits == trials
    assert right_pair_hits == trials
    assert middle_pair_reproductions == trials
    assert poison_passes == 0


if __name__ == "__main__":
    main()
