#!/usr/bin/env python3
"""Synthetic-only xoshiro256++ inversion using native XOR plus carry SAT.

This program has no archive, source, acceptance, or candidate-file inputs.
It generates planted states and poisoned output sequences locally, validates
the gate-level circuit against planted witnesses, then asks CryptoMiniSat to
recover the initial 256-bit state from six complete 64-bit outputs.
"""
import argparse
import json
import random
import time

from pycryptosat import Solver

MASK = (1 << 64) - 1
SEED = 0x48313720261129
OUTPUT_COUNT = 6


def rotl(value, shift):
    return ((value << shift) | (value >> (64 - shift))) & MASK


def step_words(state):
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


def linear_step_words(state):
    """Equivalent GF(2)-linear xoshiro256++ state transition."""
    s0, s1, s2, s3 = state
    return (
        s0 ^ s3 ^ s1,
        s1 ^ s2 ^ s0,
        s2 ^ s0 ^ ((s1 << 17) & MASK),
        rotl(s3 ^ s1, 45),
    )


def generate_outputs(state, count=OUTPUT_COUNT):
    result = []
    for _ in range(count):
        output, state = step_words(state)
        result.append(output)
    return result


class Circuit:
    """Gate-level full-state model with native XOR clauses and carry CNF."""

    def __init__(self):
        self.variable_count = 0
        self.clauses = []
        self.xor_clauses = []
        self.gates = []

    def new_var(self):
        self.variable_count += 1
        return self.variable_count

    def word(self):
        return [self.new_var() for _ in range(64)]

    def xor(self, *inputs):
        if len(inputs) == 1:
            return inputs[0]
        output = self.new_var()
        # output XOR inputs == 0
        self.xor_clauses.append(([output, *inputs], False))
        self.gates.append(("xor", output, inputs))
        return output

    def and2(self, left, right):
        output = self.new_var()
        self.clauses.extend((
            (-left, -right, output),
            (left, -output),
            (right, -output),
        ))
        self.gates.append(("and", output, (left, right)))
        return output

    def majority(self, a, b, c):
        output = self.new_var()
        self.clauses.extend((
            (-a, -b, output),
            (-a, -c, output),
            (-b, -c, output),
            (a, b, -output),
            (a, c, -output),
            (b, c, -output),
        ))
        self.gates.append(("majority", output, (a, b, c)))
        return output

    @staticmethod
    def rotate(word, shift):
        return [word[(i - shift) % 64] for i in range(64)]

    def add(self, left, right):
        """64-bit modular addition; discard the final carry-out."""
        result = [self.xor(left[0], right[0])]
        carry = self.and2(left[0], right[0])
        for i in range(1, 64):
            result.append(self.xor(left[i], right[i], carry))
            if i < 63:
                carry = self.majority(left[i], right[i], carry)
        return result

    def emit(self, state):
        s0, _, _, s3 = state
        return self.add(self.rotate(self.add(s0, s3), 23), s0)

    def transition(self, state):
        s0, s1, s2, s3 = state
        next_s0 = [self.xor(s0[i], s3[i], s1[i]) for i in range(64)]
        next_s1 = [self.xor(s1[i], s2[i], s0[i]) for i in range(64)]
        next_s2 = [
            self.xor(s2[i], s0[i]) if i < 17
            else self.xor(s2[i], s0[i], s1[i - 17])
            for i in range(64)
        ]
        next_s3 = self.rotate(
            [self.xor(s3[i], s1[i]) for i in range(64)], 45
        )
        return [next_s0, next_s1, next_s2, next_s3]

    def observe(self, word, value):
        for i, variable in enumerate(word):
            self.clauses.append(
                (variable if (value >> i) & 1 else -variable,)
            )

    def build(self, outputs):
        root = [self.word() for _ in range(4)]
        state = root
        for value in outputs:
            self.observe(self.emit(state), value)
            state = self.transition(state)
        return root

    def validate_witness(self, root, planted_state):
        """Evaluate every emitted gate and constraint on a known state."""
        assignment = {}
        for word_index, word in enumerate(root):
            for bit_index, variable in enumerate(word):
                assignment[variable] = (planted_state[word_index] >> bit_index) & 1

        for operation, output, inputs in self.gates:
            values = [assignment[variable] for variable in inputs]
            if operation == "xor":
                value = 0
                for bit in values:
                    value ^= bit
            elif operation == "and":
                value = values[0] & values[1]
            else:
                value = int(sum(values) >= 2)
            assignment[output] = value

        if len(assignment) != self.variable_count:
            return False
        for clause in self.clauses:
            if not any(
                assignment[abs(literal)] if literal > 0
                else 1 - assignment[abs(literal)]
                for literal in clause
            ):
                return False
        for literals, rhs in self.xor_clauses:
            parity = 0
            for variable in literals:
                parity ^= assignment[variable]
            if parity != int(rhs):
                return False
        return True

    def solver(self, seconds):
        engine = Solver(time_limit=seconds, threads=1, verbose=0)
        for clause in self.clauses:
            engine.add_clause(list(clause))
        for literals, rhs in self.xor_clauses:
            engine.add_xor_clause(list(literals), rhs)
        return engine

    @staticmethod
    def recover_state(root, model):
        return tuple(
            sum(int(model[variable]) << bit for bit, variable in enumerate(word))
            for word in root
        )


def status_name(sat):
    if sat is True:
        return "SAT"
    if sat is False:
        return "UNSAT"
    return "UNKNOWN"


def solve_positive(state, outputs, timeout):
    circuit = Circuit()
    root = circuit.build(outputs)
    witness_ok = circuit.validate_witness(root, state)
    if not witness_ok:
        return {
            "status": "CIRCUIT_WITNESS_FAILURE",
            "exact": False,
            "replay": False,
            "witness": False,
            "seconds": 0.0,
            "variables": circuit.variable_count,
            "cnf": len(circuit.clauses),
            "xor": len(circuit.xor_clauses),
        }

    engine = circuit.solver(timeout)
    started = time.monotonic()
    sat, model = engine.solve()
    elapsed = time.monotonic() - started
    status = status_name(sat)
    exact = False
    replay = False
    if sat is True:
        recovered = circuit.recover_state(root, model)
        exact = recovered == state
        replay = generate_outputs(recovered, len(outputs)) == outputs

    return {
        "status": status,
        "exact": exact,
        "replay": replay,
        "witness": witness_ok,
        "seconds": round(elapsed, 3),
        "variables": circuit.variable_count,
        "cnf": len(circuit.clauses),
        "xor": len(circuit.xor_clauses),
    }


def solve_poison(outputs, timeout):
    circuit = Circuit()
    circuit.build(outputs)
    engine = circuit.solver(timeout)
    started = time.monotonic()
    sat, _ = engine.solve()
    return {
        "status": status_name(sat),
        "seconds": round(time.monotonic() - started, 3),
        "variables": circuit.variable_count,
        "cnf": len(circuit.clauses),
        "xor": len(circuit.xor_clauses),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=lambda x: int(x, 0), default=SEED)
    parser.add_argument("--cases", type=int, default=8)
    parser.add_argument("--positive-timeout", type=float, default=60.0)
    parser.add_argument("--poison-timeout", type=float, default=30.0)
    args = parser.parse_args()
    if args.cases < 1 or args.cases > 16:
        parser.error("--cases must be between 1 and 16")

    started = time.monotonic()
    rng = random.Random(args.seed)
    positives = []
    poisons = []
    witness_checks = 0
    circuit_shape = None

    for case_index in range(args.cases):
        state = tuple(rng.getrandbits(64) for _ in range(4))
        if not any(state):
            state = (1, 0, 0, 0)
        outputs = generate_outputs(state)
        positive = solve_positive(state, outputs, args.positive_timeout)
        positives.append(positive)
        witness_checks += int(positive["witness"])
        circuit_shape = {
            "variables": positive["variables"],
            "cnf": positive["cnf"],
            "xor": positive["xor"],
        }

        poison_a = outputs.copy()
        poison_a[4] ^= 1 << ((7 * case_index + 3) % 64)
        poisons.append(solve_poison(poison_a, args.poison_timeout))

        poison_b = outputs.copy()
        poison_b[5] ^= 1 << ((11 * case_index + 5) % 64)
        poisons.append(solve_poison(poison_b, args.poison_timeout))

    positive_sat = sum(row["status"] == "SAT" for row in positives)
    positive_exact = sum(row["exact"] for row in positives)
    positive_replay = sum(row["replay"] for row in positives)
    poison_unsat = sum(row["status"] == "UNSAT" for row in poisons)
    poison_sat = sum(row["status"] == "SAT" for row in poisons)
    poison_unknown = sum(row["status"] == "UNKNOWN" for row in poisons)
    positive_unknown = sum(row["status"] == "UNKNOWN" for row in positives)
    positive_unsat = sum(row["status"] == "UNSAT" for row in positives)

    result = {
        "model": "xoshiro256++ full-state native-XOR plus carry-CNF",
        "seed": hex(args.seed),
        "positive_cases": args.cases,
        "positive_sat": positive_sat,
        "positive_exact_recoveries": positive_exact,
        "positive_full_replays": positive_replay,
        "positive_unsat": positive_unsat,
        "positive_unknown": positive_unknown,
        "poison_controls": len(poisons),
        "poison_unsat": poison_unsat,
        "poison_sat": poison_sat,
        "poison_unknown": poison_unknown,
        "planted_witnesses_checked": witness_checks,
        "circuit_shape_per_case": circuit_shape,
        "elapsed_seconds": round(time.monotonic() - started, 3),
        "gate_pass": (
            positive_exact == args.cases
            and positive_replay == args.cases
            and poison_unsat == len(poisons)
        ),
    }
    print(json.dumps(result, sort_keys=True))
    if not result["gate_pass"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
