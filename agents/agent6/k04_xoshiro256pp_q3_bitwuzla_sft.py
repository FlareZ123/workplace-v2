#!/usr/bin/env python3
"""Synthetic-only q3-reduced xoshiro256++ solver using Bitwuzla QF_BV."""
import argparse
import json
import random
import time

import bitwuzla
from bitwuzla import Kind, Option, Options, Result, TermManager

MASK = (1 << 64) - 1
SEED = 0x48313720261129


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


def outputs(state, count):
    result = []
    for _ in range(count):
        value, state = step(state)
        result.append(value)
    return result


def advance(state, count):
    for _ in range(count):
        _, state = step(state)
    return state


def reconstruct_initial_state(q0, d0, b0, b1):
    """Reconstruct all four original words from the reduced q3 model."""
    return (q0, b0, b0 ^ b1 ^ q0, d0)


def reconstruct_state_from_q_last(observed, q_last):
    """Independent arithmetic reconstruction used by the synthetic gate."""
    count = len(observed)
    if count < 3:
        raise ValueError("at least three consecutive outputs are required")
    q = [None] * count
    d = [None] * count
    u = [None] * (count - 1)
    q[-1] = q_last & MASK
    for t in range(count - 1, 0, -1):
        d[t] = (rotr((observed[t] - q[t]) & MASK, 23) - q[t]) & MASK
        u[t - 1] = rotr(d[t], 45)
        q[t - 1] = q[t] ^ u[t - 1]
    d[0] = (rotr((observed[0] - q[0]) & MASK, 23) - q[0]) & MASK
    b0 = d[0] ^ u[0]
    b1 = rotl(u[0], 45) ^ u[1]
    return reconstruct_initial_state(q[0], d[0], b0, b1)


def q3_witness_valid(observed, q_last):
    count = len(observed)
    q = [None] * count
    d = [None] * count
    u = [None] * (count - 1)
    b = [None] * (count - 1)
    q[-1] = q_last
    for t in range(count - 1, 0, -1):
        d[t] = (rotr((observed[t] - q[t]) & MASK, 23) - q[t]) & MASK
        q[t - 1] = q[t] ^ rotr(d[t], 45)
    d[0] = (rotr((observed[0] - q[0]) & MASK, 23) - q[0]) & MASK
    for t in range(count - 1):
        u[t] = q[t] ^ q[t + 1]
        b[t] = d[t] ^ u[t]
    return all(
        b[t + 2] == (b[t] ^ ((b[t] << 17) & MASK) ^ q[t + 1])
        for t in range(count - 3)
    )


class Q3Model:
    def __init__(self, observed):
        self.tm = TermManager()
        self.sort = self.tm.mk_bv_sort(64)
        self.zero = self.tm.mk_bv_value(self.sort, 0)
        self.val = lambda value: self.tm.mk_bv_value(self.sort, value & MASK)
        self.q = [None] * len(observed)
        self.d = [None] * len(observed)
        self.u = [None] * (len(observed) - 1)
        self.b = [None] * (len(observed) - 1)
        self.q[-1] = self.tm.mk_const(self.sort, "q_last")

        def op(kind, *terms):
            return self.tm.mk_term(kind, list(terms))

        def sub(a, b):
            return op(Kind.BV_SUB, a, b)

        def xor(a, b):
            return op(Kind.BV_XOR, a, b)

        def ror(a, amount):
            return self.tm.mk_term(Kind.BV_RORI, [a], [amount])

        for t in range(len(observed) - 1, 0, -1):
            temp = ror(sub(self.val(observed[t]), self.q[t]), 23)
            self.d[t] = sub(temp, self.q[t])
            self.q[t - 1] = xor(self.q[t], ror(self.d[t], 45))

        temp0 = ror(sub(self.val(observed[0]), self.q[0]), 23)
        self.d[0] = sub(temp0, self.q[0])

        for t in range(len(observed) - 1):
            self.u[t] = xor(self.q[t], self.q[t + 1])
            self.b[t] = xor(self.d[t], self.u[t])

        self.constraints = []
        for t in range(len(observed) - 3):
            shifted = op(Kind.BV_SHL, self.b[t], self.val(17))
            rhs = xor(xor(self.b[t], shifted), self.q[t + 1])
            self.constraints.append(op(Kind.EQUAL, self.b[t + 2], rhs))

    def make_solver(self, blocked):
        opts = Options()
        opts.set(Option.PRODUCE_MODELS, True)
        solver = bitwuzla.Bitwuzla(self.tm, opts)
        for constraint in self.constraints:
            solver.assert_formula(constraint)
        for q_last in blocked:
            equal = self.tm.mk_term(
                Kind.EQUAL, [self.q[-1], self.val(q_last)]
            )
            solver.assert_formula(self.tm.mk_term(Kind.NOT, [equal]))
        return solver

    @staticmethod
    def check(solver, timeout):
        started = time.monotonic()
        solver.configure_terminator(
            lambda: time.monotonic() - started >= timeout
        )
        result = solver.check_sat()
        return result, time.monotonic() - started

    @staticmethod
    def value(solver, term):
        return int(solver.get_value(term).value(16), 16)

    def recover_state(self, solver):
        q0 = self.value(solver, self.q[0])
        d0 = self.value(solver, self.d[0])
        b0 = self.value(solver, self.b[0])
        b1 = self.value(solver, self.b[1])
        return reconstruct_initial_state(q0, d0, b0, b1)


def result_name(result):
    if result == Result.SAT:
        return "SAT"
    if result == Result.UNSAT:
        return "UNSAT"
    return "UNKNOWN"


def enumerate_positive(planted, observed, timeout, max_models):
    planted_q_last = advance(planted, len(observed) - 1)[0]
    if not q3_witness_valid(observed, planted_q_last):
        return {"status": "WITNESS_FAILURE", "count": 0, "planted": False,
                "all_replay": False, "seconds": 0.0}

    model = Q3Model(observed)
    blocked = []
    started = time.monotonic()
    states = []
    terminal = "UNKNOWN"
    while len(states) < max_models:
        solver = model.make_solver(blocked)
        result, _ = model.check(solver, timeout)
        terminal = result_name(result)
        if result != Result.SAT:
            break
        recovered = model.recover_state(solver)
        if outputs(recovered, len(observed)) != observed:
            raise AssertionError("Bitwuzla model failed independent full-output replay")
        states.append(recovered)
        blocked.append(model.value(solver, model.q[-1]))
    else:
        terminal = "MODEL_LIMIT"

    return {
        "status": terminal,
        "count": len(states),
        "planted": planted in states,
        "all_replay": bool(states),
        "seconds": round(time.monotonic() - started, 3),
    }


def solve_poison(observed, timeout):
    model = Q3Model(observed)
    solver = model.make_solver([])
    result, _ = model.check(solver, timeout)
    return result_name(result)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=lambda x: int(x, 0), default=SEED)
    parser.add_argument("--cases", type=int, default=4)
    parser.add_argument("--positive-timeout", type=float, default=60.0)
    parser.add_argument("--poison-timeout", type=float, default=30.0)
    parser.add_argument("--max-models", type=int, default=4)
    args = parser.parse_args()
    if not 1 <= args.cases <= 8:
        parser.error("--cases must be between 1 and 8")

    rng = random.Random(args.seed)
    four_rows, six_rows, poison_rows = [], [], []
    started = time.monotonic()
    for case_index in range(args.cases):
        planted = tuple(rng.getrandbits(64) for _ in range(4))
        if not any(planted):
            planted = (1, 0, 0, 0)
        four = outputs(planted, 4)
        six = outputs(planted, 6)
        if reconstruct_state_from_q_last(four, advance(planted, 3)[0]) != planted:
            raise AssertionError("four-output q3 reconstruction failed synthetic state check")
        if reconstruct_state_from_q_last(six, advance(planted, 5)[0]) != planted:
            raise AssertionError("six-output q3 reconstruction failed synthetic state check")
        four_rows.append(enumerate_positive(
            planted, four, args.positive_timeout, args.max_models
        ))
        six_rows.append(enumerate_positive(
            planted, six, args.positive_timeout, args.max_models
        ))

        poison_a = six.copy()
        poison_a[4] ^= 1 << ((7 * case_index + 3) % 64)
        poison_rows.append(solve_poison(poison_a, args.poison_timeout))
        poison_b = six.copy()
        poison_b[5] ^= 1 << ((11 * case_index + 5) % 64)
        poison_rows.append(solve_poison(poison_b, args.poison_timeout))

    def summarize(rows):
        return {
            "cases": len(rows),
            "enumeration_complete": sum(row["status"] == "UNSAT" for row in rows),
            "unknown": sum(row["status"] == "UNKNOWN" for row in rows),
            "model_limit": sum(row["status"] == "MODEL_LIMIT" for row in rows),
            "planted_recovered": sum(bool(row["planted"]) for row in rows),
            "full_replay": sum(bool(row["all_replay"]) for row in rows),
            "model_counts": [row["count"] for row in rows],
        }

    result = {
        "model": "xoshiro256++ q3-only Bitwuzla QF_BV",
        "backend_version": "0.9.1",
        "seed": hex(args.seed),
        "four_output_positive": summarize(four_rows),
        "six_output_positive": summarize(six_rows),
        "six_output_poison": {
            "cases": len(poison_rows),
            "unsat": sum(row == "UNSAT" for row in poison_rows),
            "sat": sum(row == "SAT" for row in poison_rows),
            "unknown": sum(row == "UNKNOWN" for row in poison_rows),
        },
        "elapsed_seconds": round(time.monotonic() - started, 3),
    }
    result["gate_pass"] = (
        result["four_output_positive"]["enumeration_complete"] == args.cases
        and result["four_output_positive"]["planted_recovered"] == args.cases
        and result["four_output_positive"]["full_replay"] == args.cases
        and result["six_output_positive"]["enumeration_complete"] == args.cases
        and result["six_output_positive"]["planted_recovered"] == args.cases
        and result["six_output_positive"]["full_replay"] == args.cases
        and result["six_output_poison"]["unsat"] == len(poison_rows)
    )
    print(json.dumps(result, sort_keys=True))
    if not result["gate_pass"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
