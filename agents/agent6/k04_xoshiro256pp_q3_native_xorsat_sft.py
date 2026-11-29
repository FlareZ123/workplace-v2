#!/usr/bin/env python3
"""Synthetic-only q3-reduced xoshiro256++ native-XOR/borrow-CNF solver.

No H-17 archive, source, acceptance, or candidate files are read. The only
inputs are deterministic synthetic states generated in this process.
"""
import argparse
import json
import random
import time

from pycryptosat import Solver

MASK = (1 << 64) - 1
SEED = 0x48313720261129


def rotl(x, n):
    return ((x << n) | (x >> (64 - n))) & MASK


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


class Circuit:
    """One-word q3 reduction, encoded as native XOR plus borrow CNF."""

    def __init__(self):
        self.n = 0
        self.clauses = []
        self.xors = []
        self.gates = []
        self.zero = self.new_var()
        self.clauses.append((-self.zero,))

    def new_var(self):
        self.n += 1
        return self.n

    def xor(self, *inputs):
        if len(inputs) == 1:
            return inputs[0]
        out = self.new_var()
        self.xors.append(([out, *inputs], False))
        self.gates.append(("xor", out, inputs))
        return out

    def xor_const(self, inputs, rhs):
        out = self.new_var()
        self.xors.append(([out, *inputs], bool(rhs)))
        self.gates.append(("xor_const", out, tuple(inputs), bool(rhs)))
        return out

    def and2(self, a, b):
        out = self.new_var()
        self.clauses.extend(((-a, -b, out), (a, -out), (b, -out)))
        self.gates.append(("and", out, (a, b)))
        return out

    def or2(self, a, b):
        out = self.new_var()
        self.clauses.extend(((a, b, -out), (-a, out), (-b, out)))
        self.gates.append(("or", out, (a, b)))
        return out

    def majority_signed(self, a, b, c):
        out = self.new_var()
        self.clauses.extend((
            (-a, -b, out), (-a, -c, out), (-b, -c, out),
            (a, b, -out), (a, c, -out), (b, c, -out),
        ))
        self.gates.append(("majority", out, (a, b, c)))
        return out

    @staticmethod
    def ror(word, shift):
        return [word[(i + shift) % 64] for i in range(64)]

    def subtract_constant(self, constant, word):
        """constant - word modulo 2^64, with constant-bit borrow simplification."""
        result = []
        borrow = self.zero
        for i in range(64):
            bit = (constant >> i) & 1
            result.append(self.xor_const((word[i], borrow), bit))
            if i < 63:
                borrow = (
                    self.or2(word[i], borrow)
                    if bit == 0 else self.and2(word[i], borrow)
                )
        return result

    def subtract(self, left, right):
        """left - right modulo 2^64."""
        result = []
        borrow = self.zero
        for i in range(64):
            result.append(self.xor(left[i], right[i], borrow))
            if i < 63:
                borrow = self.majority_signed(-left[i], right[i], borrow)
        return result

    def xor_words(self, left, right):
        return [self.xor(a, b) for a, b in zip(left, right)]

    def reverse_output(self, output, q):
        temp = self.subtract_constant(output, q)
        d = self.subtract(self.ror(temp, 23), q)
        q_previous = self.xor_words(q, self.ror(d, 45))
        return q_previous, d

    def build(self, observed):
        count = len(observed)
        if count not in (4, 6):
            raise ValueError("only four- and six-output models are supported")
        q = [None] * count
        d = [None] * count
        u = [None] * (count - 1)
        b = [None] * (count - 1)
        q[-1] = [self.new_var() for _ in range(64)]

        for t in range(count - 1, 0, -1):
            q[t - 1], d[t] = self.reverse_output(observed[t], q[t])

        d[0] = self.subtract(
            self.ror(self.subtract_constant(observed[0], q[0]), 23),
            q[0],
        )

        for t in range(count - 1):
            u[t] = self.xor_words(q[t], q[t + 1])
            b[t] = self.xor_words(d[t], u[t])

        # b[t+2] = b[t] XOR (b[t] << 17) XOR q[t+1].
        for t in range(count - 3):
            for bit in range(64):
                literals = [b[t + 2][bit], b[t][bit], q[t + 1][bit]]
                if bit >= 17:
                    literals.append(b[t][bit - 17])
                self.xors.append((literals, False))

        return {"q": q, "d": d, "b": b, "root": q[-1]}

    def evaluate_witness(self, model, root_value):
        """Validate all emitted CNF/XOR constraints on a planted q_last."""
        values = {self.zero: 0}
        for bit, variable in enumerate(model["root"]):
            values[variable] = (root_value >> bit) & 1

        for operation, out, inputs, *extra in self.gates:
            bits = [values[abs(v)] if v > 0 else 1 - values[abs(v)] for v in inputs]
            if operation == "xor":
                value = 0
                for bit in bits:
                    value ^= bit
            elif operation == "xor_const":
                value = int(extra[0])
                for bit in bits:
                    value ^= bit
            elif operation == "and":
                value = bits[0] & bits[1]
            elif operation == "or":
                value = bits[0] | bits[1]
            else:
                value = int(sum(bits) >= 2)
            values[out] = value

        for clause in self.clauses:
            if not any(
                values[abs(lit)] if lit > 0 else 1 - values[abs(lit)]
                for lit in clause
            ):
                return False
        for literals, rhs in self.xors:
            parity = 0
            for lit in literals:
                parity ^= values[abs(lit)] if lit > 0 else 1 - values[abs(lit)]
            if parity != int(rhs):
                return False
        return True

    @staticmethod
    def word_value(word, model):
        return sum(int(model[v]) << bit for bit, v in enumerate(word))

    def recover_state(self, circuit_model, solver_model):
        q0 = self.word_value(circuit_model["q"][0], solver_model)
        d0 = self.word_value(circuit_model["d"][0], solver_model)
        b0 = self.word_value(circuit_model["b"][0], solver_model)
        b1 = self.word_value(circuit_model["b"][1], solver_model)
        return (q0, b0, b0 ^ b1 ^ q0, d0)

    def make_solver(self, timeout):
        solver = Solver(time_limit=timeout, threads=1, verbose=0)
        for clause in self.clauses:
            solver.add_clause(list(clause))
        for literals, rhs in self.xors:
            solver.add_xor_clause(list(literals), rhs)
        return solver


def sat_status(value):
    return "SAT" if value is True else "UNSAT" if value is False else "UNKNOWN"


def enumerate_positive(planted, observed, timeout, max_models):
    circuit = Circuit()
    model = circuit.build(observed)
    planted_q_last = advance(planted, len(observed) - 1)[0]
    if not circuit.evaluate_witness(model, planted_q_last):
        return {
            "status": "WITNESS_FAILURE", "count": 0, "planted": False,
            "all_replay": False, "seconds": 0.0,
            "shape": {"vars": circuit.n, "cnf": len(circuit.clauses),
                      "xor": len(circuit.xors)},
        }

    solver = circuit.make_solver(timeout)
    started = time.monotonic()
    recovered_states = []
    terminal = "UNKNOWN"
    while len(recovered_states) < max_models:
        sat, solver_model = solver.solve()
        terminal = sat_status(sat)
        if sat is not True:
            break
        recovered = circuit.recover_state(model, solver_model)
        if outputs(recovered, len(observed)) != observed:
            raise AssertionError("SAT model failed independent full-output replay")
        recovered_states.append(recovered)
        blocking = [
            -v if solver_model[v] else v for v in model["root"]
        ]
        solver.add_clause(blocking)
    else:
        terminal = "MODEL_LIMIT"

    return {
        "status": terminal,
        "count": len(recovered_states),
        "planted": planted in recovered_states,
        "all_replay": bool(recovered_states),
        "seconds": round(time.monotonic() - started, 3),
        "shape": {"vars": circuit.n, "cnf": len(circuit.clauses),
                  "xor": len(circuit.xors)},
    }


def solve_poison(observed, timeout):
    circuit = Circuit()
    circuit.build(observed)
    solver = circuit.make_solver(timeout)
    started = time.monotonic()
    sat, _ = solver.solve()
    return {
        "status": sat_status(sat),
        "seconds": round(time.monotonic() - started, 3),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=lambda x: int(x, 0), default=SEED)
    parser.add_argument("--cases", type=int, default=4)
    parser.add_argument("--positive-timeout", type=float, default=45.0)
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
        "model": "xoshiro256++ q3-only native-XOR plus borrow-CNF",
        "seed": hex(args.seed),
        "four_output_positive": summarize(four_rows),
        "six_output_positive": summarize(six_rows),
        "six_output_poison": {
            "cases": len(poison_rows),
            "unsat": sum(row["status"] == "UNSAT" for row in poison_rows),
            "sat": sum(row["status"] == "SAT" for row in poison_rows),
            "unknown": sum(row["status"] == "UNKNOWN" for row in poison_rows),
        },
        "four_output_circuit": four_rows[0]["shape"] if four_rows else None,
        "six_output_circuit": six_rows[0]["shape"] if six_rows else None,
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
