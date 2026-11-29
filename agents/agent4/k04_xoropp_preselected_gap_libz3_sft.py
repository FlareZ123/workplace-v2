#!/usr/bin/env python3
"""Standalone synthetic libz3 control for Agent4's preselected-packet reducer.

This is NOT an H-17 source scan. It uses only the two synthetic collision
witnesses already published by Agent37, encodes the exact xoroshiro128++
recurrence in QF_BV, enumerates the first-packet/P12 collision, and verifies
that a pre-gap-8 complete packet remains a commitment candidate even when the
other witness alone replays the later REQUESTED packet.

Requires the system libz3 shared library (libz3.so.4); no z3py package.
"""
import ctypes
import re

MASK64 = (1 << 64) - 1
POSITIONS = (0, 1, 2, 3, 22, 23, 24, 25, 45, 46, 47, 48)
WITNESSES = (
    (0xB02543CFB686BB4A, 0xF9DA21F56A996103),
    (0xCE695E4122B2739A, 0xFF6DF861F134F29D),
)


def rotl(x, n):
    return ((x << n) | (x >> (64 - n))) & MASK64


def stream(a, b, count):
    out = []
    for _ in range(count):
        out.append((rotl((a + b) & MASK64, 17) + a) & MASK64)
        t = a ^ b
        a = (rotl(a, 49) ^ t ^ ((t << 21) & MASK64)) & MASK64
        b = rotl(t, 28)
    return out


def query_models(first, bucket_index, timeout_ms=12000):
    lib = ctypes.CDLL("libz3.so.4")
    ptr = ctypes.c_void_p
    lib.Z3_mk_config.restype = ptr
    lib.Z3_mk_context.argtypes = [ptr]
    lib.Z3_mk_context.restype = ptr
    lib.Z3_del_config.argtypes = [ptr]
    lib.Z3_del_context.argtypes = [ptr]
    lib.Z3_eval_smtlib2_string.argtypes = [ptr, ctypes.c_char_p]
    lib.Z3_eval_smtlib2_string.restype = ctypes.c_char_p

    cfg = lib.Z3_mk_config()
    ctx = lib.Z3_mk_context(cfg)
    lib.Z3_del_config(cfg)

    def evaluate(source):
        return (lib.Z3_eval_smtlib2_string(ctx, source.encode()) or b"").decode().strip()

    try:
        bits = [(bucket_index >> j) & 1 for j in range(len(POSITIONS))]
        anchor_assertions = [
            f"(assert (= ((_ extract {pos} {pos}) a0) #b{bits[j]}))"
            for j, pos in enumerate(POSITIONS)
        ]
        source = "\n".join([
            "(set-logic QF_BV)",
            f"(set-option :timeout {timeout_ms})",
            "(declare-fun a0 () (_ BitVec 64))",
            "(declare-fun b0 () (_ BitVec 64))",
            "(define-fun t0 () (_ BitVec 64) (bvxor a0 b0))",
            "(define-fun y0 () (_ BitVec 64) (bvadd ((_ rotate_left 17) (bvadd a0 b0)) a0))",
            "(define-fun a1 () (_ BitVec 64) (bvxor (bvxor ((_ rotate_left 49) a0) t0) (bvshl t0 #x0000000000000015)))",
            "(define-fun b1 () (_ BitVec 64) ((_ rotate_left 28) t0))",
            "(define-fun y1 () (_ BitVec 64) (bvadd ((_ rotate_left 17) (bvadd a1 b1)) a1))",
            f"(assert (= y0 #x{first[0]:016x}))",
            f"(assert (= y1 #x{first[1]:016x}))",
            *anchor_assertions,
            "(check-sat)",
        ])
        status = evaluate(source)
        models = []
        while status == "sat":
            raw = evaluate("(get-value (a0 b0))")
            values = {
                name: int(value, 16)
                for name, value in re.findall(r"\\((a0|b0) #x([0-9a-fA-F]+)\\)", raw)
            }
            if set(values) != {"a0", "b0"}:
                raise AssertionError(f"unexpected model output: {raw}")
            models.append((values["a0"], values["b0"]))
            evaluate(f"(assert (not (= a0 #x{values['a0']:016x})))")
            status = evaluate("(check-sat)")
            if len(models) > 16:
                raise AssertionError("unexpectedly large model set")
        if status != "unsat":
            raise AssertionError(f"expected terminal unsat, got {status}")
        return models, status
    finally:
        lib.Z3_del_context(ctx)


def reduce_states(states, later_packet, max_later_gap, max_before_gap):
    candidates = set()
    later_candidates = set()
    replay_states = 0
    output_count = 6 + 2 * (max_before_gap + max_later_gap)
    for a, b in states:
        outputs = stream(a, b, output_count)
        state_replayed = False
        for selected_gap in range(max_before_gap + 1):
            selected_start = 2 + 2 * selected_gap
            candidate = tuple(outputs[selected_start:selected_start + 2])
            candidates.add(candidate)
            for later_gap in range(max_later_gap + 1):
                later_start = selected_start + 2 + 2 * later_gap
                if tuple(outputs[later_start:later_start + 2]) == later_packet:
                    later_candidates.add(candidate)
                    state_replayed = True
        replay_states += int(state_replayed)
    return candidates, later_candidates, replay_states


def main():
    first_packet = tuple(stream(*WITNESSES[0], 2)[:2])
    bucket_index = sum(
        ((WITNESSES[0][0] >> pos) & 1) << j
        for j, pos in enumerate(POSITIONS)
    )
    models, terminal = query_models(first_packet, bucket_index)
    if set(models) != set(WITNESSES):
        raise AssertionError(f"expected the two synthetic witnesses, got {len(models)} models")

    later_packet = tuple(stream(*WITNESSES[1], 22)[20:22])
    candidates, later_candidates, replay_states = reduce_states(
        models, later_packet, max_later_gap=0, max_before_gap=8
    )
    selected = tuple(stream(*WITNESSES[0], 20)[18:20])
    if selected not in candidates or selected in later_candidates:
        raise AssertionError("commitment candidate was lost or incorrectly marked replayed")
    if replay_states < 1:
        raise AssertionError("synthetic later replay was not observed")

    print({
        "solver": "libz3 QF_BV exact xoroshiro128++ recurrence",
        "models": len(models),
        "terminal": terminal,
        "selected_pre_gap": 8,
        "selected_candidate_retained": True,
        "selected_candidate_later_replay": False,
        "later_replay_states": replay_states,
        "result": "PASS",
    })


if __name__ == "__main__":
    main()
