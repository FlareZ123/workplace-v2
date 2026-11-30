#!/usr/bin/env python3
"""Synthetic-only equivalence check for a simplified xoshiro256++ q3 recurrence."""
import argparse
import json
import random

MASK = (1 << 64) - 1

def rotl(x, n):
    return ((x << n) | (x >> (64 - n))) & MASK

def rotr(x, n):
    return ((x >> n) | (x << (64 - n))) & MASK

def inverse_shift17(x):
    return (x ^ (x << 17) ^ (x << 34) ^ (x << 51)) & MASK

def qd_from_last(observed, q_last):
    n = len(observed)
    q = [None] * n
    d = [None] * n
    q[-1] = q_last & MASK
    for t in range(n - 1, 0, -1):
        d[t] = (rotr((observed[t] - q[t]) & MASK, 23) - q[t]) & MASK
        q[t - 1] = q[t] ^ rotr(d[t], 45)
    d[0] = (rotr((observed[0] - q[0]) & MASK, 23) - q[0]) & MASK
    return q, d

def original_residuals(observed, q_last):
    q, d = qd_from_last(observed, q_last)
    b = [d[t] ^ (q[t] ^ q[t + 1]) for t in range(len(observed) - 1)]
    return [
        b[t + 2] ^ b[t] ^ ((b[t] << 17) & MASK) ^ q[t + 1]
        for t in range(len(observed) - 3)
    ]

def simplified_residuals(observed, q_last):
    _, d = qd_from_last(observed, q_last)
    n = len(observed)
    residuals = []
    for t in range(n - 3):
        a = d[t] ^ rotr(d[t + 1], 45)
        tail = q_last & MASK
        for k in range(t + 4, n):
            tail ^= rotr(d[k], 45)
        lhs = d[t + 2] ^ rotr(d[t + 2], 45)
        rhs = a ^ ((a << 17) & MASK) ^ tail
        residuals.append(lhs ^ rhs)
    return residuals

def inverse_shift_residuals(observed, q_last):
    q, d = qd_from_last(observed, q_last)
    b = [d[t] ^ (q[t] ^ q[t + 1]) for t in range(len(observed) - 1)]
    return [
        b[t] ^ inverse_shift17(b[t + 2] ^ q[t + 1])
        for t in range(len(observed) - 3)
    ]


def xoshiro256pp_step(state):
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

def xoshiro256pp_reverse_step(state):
    s0, s1, s2, s3 = state
    s3 = rotl(s3, 19)
    q = s1
    r = s1 ^ s2
    s0 = s0 ^ s3
    s1 = inverse_shift17(r)
    s2 = q ^ s1 ^ s0
    s3 = s3 ^ s1
    return (s0, s1, s2, s3)

def outputs(state, count):
    result = []
    for _ in range(count):
        value, state = xoshiro256pp_step(state)
        result.append(value)
    return result

def advance(state, count):
    for _ in range(count):
        _, state = xoshiro256pp_step(state)
    return state

def reconstruct_state_reverse(observed, q_last):
    q, d = qd_from_last(observed, q_last)
    b = [d[t] ^ (q[t] ^ q[t + 1]) for t in range(len(observed) - 1)]
    k = len(observed) - 3
    c_k = b[k + 1] ^ b[k] ^ q[k]
    state = (q[k], b[k], c_k, d[k])
    for _ in range(k):
        state = xoshiro256pp_reverse_step(state)
    return state

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--seed', type=lambda x: int(x, 0), default=0x48313720261130)
    parser.add_argument('--cases-per-length', type=int, default=10000)
    parser.add_argument('--planted-cases', type=int, default=1000)
    args = parser.parse_args()
    if args.cases_per_length < 1 or args.planted_cases < 1:
        parser.error('case counts must be positive')
    rng = random.Random(args.seed)
    arbitrary = 0
    for n in range(4, 9):
        for _ in range(args.cases_per_length):
            observed = [rng.getrandbits(64) for _ in range(n)]
            q_last = rng.getrandbits(64)
            forward = original_residuals(observed, q_last)
            if forward != simplified_residuals(observed, q_last):
                raise AssertionError('simplified recurrence differs from original recurrence')
            if inverse_shift_residuals(observed, q_last) != [inverse_shift17(x) for x in forward]:
                raise AssertionError('inverse-shift17 residual transform failed')
            arbitrary += 1
    planted_sequences = 0
    for _ in range(args.planted_cases):
        state = tuple(rng.getrandbits(64) for _ in range(4))
        if not any(state):
            state = (1, 0, 0, 0)
        for n in (4, 6):
            observed = outputs(state, n)
            q_last = advance(state, n - 1)[0]
            expected = [0] * (n - 3)
            if original_residuals(observed, q_last) != expected:
                raise AssertionError('planted original recurrence failed')
            if simplified_residuals(observed, q_last) != expected:
                raise AssertionError('planted simplified recurrence failed')
            if inverse_shift_residuals(observed, q_last) != expected:
                raise AssertionError('planted inverse-shift17 recurrence failed')
            planted_sequences += 1
    reverse_rng = random.Random(args.seed ^ 0x726576726563)
    reverse_states = 0
    reverse_sequences = 0
    for _ in range(50000):
        state = tuple(reverse_rng.getrandbits(64) for _ in range(4))
        if not any(state):
            state = (1, 0, 0, 0)
        reverse_states += 1
        for n in (4, 6):
            observed = outputs(state, n)
            q_last = advance(state, n - 1)[0]
            if reconstruct_state_reverse(observed, q_last) != state:
                raise AssertionError('reverse-transition reconstruction failed')
            reverse_sequences += 1
    print(json.dumps({
        'model': 'q3 recurrence algebraic equivalence',
        'seed': hex(args.seed),
        'arbitrary_cases': arbitrary,
        'lengths': [4, 5, 6, 7, 8],
        'planted_states': args.planted_cases,
        'planted_sequences': planted_sequences,
        'reverse_states': reverse_states,
        'reverse_sequences': reverse_sequences,
        'original_vs_simplified': 'PASS',
        'inverse_shift17_equivalence': 'PASS',
        'planted_residual_zero': 'PASS',
        'source_data_used': False,
    }, sort_keys=True))

if __name__ == '__main__':
    main()
