#!/usr/bin/env python3
"""Synthetic-only q3 parameterization for four xoshiro256++ outputs.

This module does not read H-17 source files or acceptance data.
"""
import random

MASK = (1 << 64) - 1


def rotl(x, n):
    return ((x << n) | (x >> (64 - n))) & MASK


def rotr(x, n):
    return ((x >> n) | (x << (64 - n))) & MASK


def step(state):
    s0, s1, s2, s3 = state
    output = (rotl((s0 + s3) & MASK, 23) + s0) & MASK
    t = (s1 << 17) & MASK
    s2 ^= s0
    s3 ^= s1
    s1 ^= s2
    s0 ^= s3
    s2 ^= t
    s3 = rotl(s3, 45)
    return output, (s0, s1, s2, s3)


def outputs(state, count=4):
    result = []
    for _ in range(count):
        value, state = step(state)
        result.append(value)
    return result


def advance(state, count):
    for _ in range(count):
        _, state = step(state)
    return state


def reconstruct_from_q3(observed, q3):
    """Return (initial_state, condition_holds) for four outputs and candidate s0_3.

    All arithmetic wraps modulo 2**64. A candidate q3 is valid only when the
    eliminated s2/s1 transition condition holds and the returned state replays.
    """
    if len(observed) != 4:
        raise ValueError("exactly four consecutive outputs are required")

    q = [0] * 4
    d = [0] * 4
    u = [0] * 3
    q[3] = q3 & MASK

    # Reverse the output/transition relation from output 3 to output 1.
    for t in (3, 2, 1):
        d[t] = (rotr((observed[t] - q[t]) & MASK, 23) - q[t]) & MASK
        u[t - 1] = rotr(d[t], 45)
        q[t - 1] = q[t] ^ u[t - 1]

    d[0] = (rotr((observed[0] - q[0]) & MASK, 23) - q[0]) & MASK
    b0 = d[0] ^ u[0]
    b1 = rotl(u[0], 45) ^ u[1]

    # Eliminate c0 from the b/c transition equations.
    lhs = rotl(u[1], 45) ^ u[2]
    rhs = b0 ^ ((b0 << 17) & MASK) ^ q[1]
    initial_state = (q[0], b0, b0 ^ b1 ^ q[0], d[0])
    return initial_state, lhs == rhs


def self_test(count=10000, seed=0x48313720261129):
    rng = random.Random(seed)
    for index in range(count):
        state = tuple(rng.getrandbits(64) for _ in range(4))
        if not any(state):
            state = (1, 0, 0, 0)
        observed = outputs(state, 4)
        q3 = advance(state, 3)[0]
        recovered, valid = reconstruct_from_q3(observed, q3)
        assert valid, f"state condition failed at synthetic case {index}"
        assert recovered == state, f"state mismatch at synthetic case {index}"
        assert outputs(recovered, 4) == observed, f"replay failed at synthetic case {index}"
    return {"cases": count, "seed": seed, "passed": True}


if __name__ == "__main__":
    print(self_test())
