#!/usr/bin/env python3
"""Synthetic-only exhaustive toy-width check of the q3 recurrence.

This is not a model of the archive's 64-bit generator. NumPy is used only to
make exhaustive enumeration at 20- and 22-bit widths practical.
"""
import numpy as np
import random
import json
import time


def rotl(x, n, width, mask):
    n %= width
    if n == 0:
        return x & mask
    return ((x << np.uint64(n)) | (x >> np.uint64(width - n))) & mask


def rotr(x, n, width, mask):
    n %= width
    if n == 0:
        return x & mask
    return ((x >> np.uint64(n)) | (x << np.uint64(width - n))) & mask


def step(state, width, mask):
    s0, s1, s2, s3 = state
    y = (int(rotl(np.uint64((s0 + s3) & mask), 23, width, mask)) + s0) & mask
    t = (s1 << 17) & mask
    s2 ^= s0
    s3 ^= s1
    s1 ^= s2
    s0 ^= s3
    s2 ^= t
    s3 = int(rotl(np.uint64(s3), 45, width, mask))
    return y, (s0 & mask, s1 & mask, s2 & mask, s3 & mask)


def outputs(state, count, width, mask):
    result = []
    for _ in range(count):
        value, state = step(state, width, mask)
        result.append(value)
    return result


def count_candidates(observed, width):
    mask = (1 << width) - 1
    n = len(observed)
    q = [None] * n
    d = [None] * n
    u = [None] * (n - 1)
    b = [None] * (n - 1)
    q[-1] = np.arange(1 << width, dtype=np.uint64)

    for t in range(n - 1, 0, -1):
        d[t] = (rotr((np.uint64(observed[t]) - q[t]) & mask, 23, width, mask) - q[t]) & mask
        u[t - 1] = rotr(d[t], 45, width, mask)
        q[t - 1] = (q[t] ^ u[t - 1]) & mask

    d[0] = (rotr((np.uint64(observed[0]) - q[0]) & mask, 23, width, mask) - q[0]) & mask
    for t in range(n - 1):
        b[t] = d[t] ^ u[t]

    valid = np.ones(q[-1].shape, dtype=bool)
    for t in range(n - 3):
        rhs = b[t] ^ ((b[t] << np.uint64(17)) & mask) ^ q[t + 1]
        valid &= (b[t + 2] == rhs)
    return [int(q[-1][i]) for i in np.flatnonzero(valid)]


def reconstruct(observed, q_last, width):
    mask = (1 << width) - 1
    n = len(observed)
    q = [0] * n
    d = [0] * n
    u = [0] * (n - 1)
    b = [0] * (n - 1)
    q[-1] = q_last
    for t in range(n - 1, 0, -1):
        d[t] = (int(rotr(np.uint64((observed[t] - q[t]) & mask), 23, width, mask)) - q[t]) & mask
        u[t - 1] = int(rotr(np.uint64(d[t]), 45, width, mask))
        q[t - 1] = q[t] ^ u[t - 1]
    d[0] = (int(rotr(np.uint64((observed[0] - q[0]) & mask), 23, width, mask)) - q[0]) & mask
    for t in range(n - 1):
        b[t] = d[t] ^ u[t]
    c0 = b[0] ^ b[1] ^ q[0]
    return q[0], b[0], c0, d[0]


def run(width, cases, seed):
    rng = random.Random(seed)
    rows = []
    mask = (1 << width) - 1
    for _ in range(cases):
        state = tuple(rng.getrandbits(width) for _ in range(4))
        if not any(state):
            state = (1, 0, 0, 0)
        observed4 = outputs(state, 4, width, mask)
        observed6 = outputs(state, 6, width, mask)

        after3 = state
        for _ in range(3):
            _, after3 = step(after3, width, mask)
        q3 = after3[0]

        after5 = state
        for _ in range(5):
            _, after5 = step(after5, width, mask)
        q5 = after5[0]

        candidates4 = count_candidates(observed4, width)
        candidates6 = count_candidates(observed6, width)
        replay4 = all(outputs(reconstruct(observed4, x, width), 4, width, mask) == observed4 for x in candidates4)
        replay6 = all(outputs(reconstruct(observed6, x, width), 6, width, mask) == observed6 for x in candidates6)
        rows.append({
            "planted_present": q3 in candidates4 and q5 in candidates6,
            "n4": len(candidates4),
            "n6": len(candidates6),
            "unique6": len(candidates6) == 1,
            "all_replay": replay4 and replay6,
        })

    return {
        "width": width,
        "cases": cases,
        "planted_all": all(x["planted_present"] for x in rows),
        "all_candidates_replay": all(x["all_replay"] for x in rows),
        "unique6_cases": sum(x["unique6"] for x in rows),
        "n4_hist": {str(k): sum(x["n4"] == k for x in rows) for k in sorted(set(x["n4"] for x in rows))},
        "n6_hist": {str(k): sum(x["n6"] == k for x in rows) for k in sorted(set(x["n6"] for x in rows))},
    }


if __name__ == "__main__":
    started = time.time()
    results = [run(20, 24, 20261129), run(22, 8, 20261130)]
    print(json.dumps({
        "synthetic_toy_widths": results,
        "elapsed_seconds": round(time.time() - started, 2),
    }, sort_keys=True))
