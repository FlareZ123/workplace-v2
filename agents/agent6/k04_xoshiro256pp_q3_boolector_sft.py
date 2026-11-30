#!/usr/bin/env python3
"""Synthetic-only Boolector gate for the xoshiro256++ q3 reduction.

No H-17 source, acceptance, candidate, or private files are read. Solver
models and synthetic words remain inside child processes and are never
printed or uploaded; only aggregate statuses are emitted.
"""
import argparse
import importlib.metadata
import json
import os
import random
import subprocess
import sys

MASK = (1 << 64) - 1
SEED = 0x48313720261129

def rotl(x, n):
    return ((x << n) | (x >> (64 - n))) & MASK

def rotr(x, n):
    return ((x >> n) | (x << (64 - n))) & MASK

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

def inverse_shift17(x):
    return (x ^ (x << 17) ^ (x << 34) ^ (x << 51)) & MASK

def reconstruct_state_direct(observed, q_last):
    q, d = qd_from_last(observed, q_last)
    u = [rotr(d[t + 1], 45) for t in range(len(observed) - 1)]
    b0 = d[0] ^ u[0]
    b1 = rotl(u[0], 45) ^ u[1]
    return (q[0], b0, b0 ^ b1 ^ q[0], d[0])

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

def reconstruct_state_reverse(observed, q_last):
    q, d = qd_from_last(observed, q_last)
    b = [d[t] ^ (q[t] ^ q[t + 1]) for t in range(len(observed) - 1)]
    k = len(observed) - 3
    c_k = b[k + 1] ^ b[k] ^ q[k]
    state = (q[k], b[k], c_k, d[k])
    for _ in range(k):
        state = xoshiro256pp_reverse_step(state)
    return state

def reconstruct_state(observed, q_last):
    direct = reconstruct_state_direct(observed, q_last)
    reverse = reconstruct_state_reverse(observed, q_last)
    if direct != reverse:
        raise AssertionError('direct and reverse state reconstructions disagree')
    return direct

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

def build_solver(observed, form, blocked_values=()):
    # Keep model generation on, but leave incremental mode disabled: Boolector
    # documents that incremental mode disables some optimization techniques.
    os.environ['BTORMODELGEN'] = '1'
    os.environ.pop('BTORINCREMENTAL', None)
    import pyboolector
    bt = pyboolector.Boolector()
    sort = bt.BitVecSort(64)
    q = [None] * len(observed)
    d = [None] * len(observed)
    q[-1] = bt.Var(sort, 'q_last')
    for t in range(len(observed) - 1, 0, -1):
        temp = bt.Ror(bt.Const(observed[t], 64) - q[t], 23)
        d[t] = temp - q[t]
        q[t - 1] = q[t] ^ bt.Ror(d[t], 45)
    temp0 = bt.Ror(bt.Const(observed[0], 64) - q[0], 23)
    d[0] = temp0 - q[0]
    b = [d[t] ^ (q[t] ^ q[t + 1]) for t in range(len(observed) - 1)]
    if form == 'inverse-shift':
        for t in range(len(observed) - 3):
            r = b[t + 2] ^ q[t + 1]
            recovered = r ^ (r << 17) ^ (r << 34) ^ (r << 51)
            bt.Assert(b[t] == recovered)
    elif form == 'simplified':
        for t in range(len(observed) - 3):
            a = d[t] ^ bt.Ror(d[t + 1], 45)
            tail = q[-1]
            for k in range(t + 4, len(observed)):
                tail = tail ^ bt.Ror(d[k], 45)
            lhs = d[t + 2] ^ bt.Ror(d[t + 2], 45)
            rhs = a ^ (a << 17) ^ tail
            bt.Assert(lhs == rhs)
    else:
        raise ValueError('unsupported recurrence form')
    for value in blocked_values:
        bt.Assert(q[-1] != bt.Const(value, 64))
    return pyboolector, bt, q[-1]

def status_name(pyboolector, bt, status):
    if status == bt.SAT:
        return 'SAT'
    if status == bt.UNSAT:
        return 'UNSAT'
    return 'UNKNOWN'

def solve_worker(payload):
    observed = payload['observed']
    form = payload['form']
    if payload['kind'] == 'poison':
        pyboolector, bt, _ = build_solver(observed, form)
        status = bt.Sat()
        return {'status': status_name(pyboolector, bt, status), 'model_count': int(status == bt.SAT)}
    planted = payload['planted']
    max_models = payload['max_models']
    blocked_values = []
    planted_found = False
    model_count = 0
    while True:
        # Rebuild with all blocking clauses before Sat(), avoiding Boolector's
        # incremental mode and retaining its non-incremental simplifications.
        pyboolector, bt, q_last = build_solver(observed, form, blocked_values)
        status = bt.Sat()
        name = status_name(pyboolector, bt, status)
        if name != 'SAT':
            return {
                'status': name,
                'model_count': model_count,
                'planted_found': planted_found,
                'all_replay': True,
                'unique': model_count == 1,
                'enumeration': 'non-incremental-rebuild',
            }
        if model_count >= max_models:
            return {
                'status': 'MODEL_LIMIT',
                'model_count': model_count,
                'planted_found': planted_found,
                'all_replay': True,
                'unique': False,
                'enumeration': 'non-incremental-rebuild',
            }
        q_value = int(q_last.assignment, 2)
        state = reconstruct_state(observed, q_value)
        if outputs(state, len(observed)) != observed:
            raise AssertionError('solver model failed independent output replay')
        if list(state) == planted:
            planted_found = True
        model_count += 1
        blocked_values.append(q_value)
        del bt, q_last

def run_case(payload, timeout):
    env = os.environ.copy()
    env['BTORMODELGEN'] = '1'
    env.pop('BTORINCREMENTAL', None)
    command = [sys.executable, os.path.abspath(__file__), '--worker']
    try:
        completed = subprocess.run(
            command, input=json.dumps(payload), text=True, capture_output=True,
            timeout=timeout, env=env, check=False
        )
    except subprocess.TimeoutExpired:
        return {'status': 'TIMEOUT'}
    if completed.returncode != 0:
        return {'status': 'PROCESS_FAILURE', 'returncode': completed.returncode}
    try:
        result = json.loads(completed.stdout)
    except Exception:
        return {'status': 'PROCESS_FAILURE', 'returncode': completed.returncode}
    if result.get('status') == 'ERROR':
        return {'status': 'PROCESS_FAILURE'}
    return result

def summarize_positive(rows):
    return {
        'cases': len(rows),
        'complete_terminal_unsat': sum(r.get('status') == 'UNSAT' for r in rows),
        'planted_found': sum(r.get('planted_found') is True for r in rows),
        'all_models_replay': sum(r.get('all_replay') is True for r in rows),
        'unique_cases': sum(r.get('status') == 'UNSAT' and r.get('unique') is True for r in rows),
        'models_total': sum(r.get('model_count', 0) for r in rows),
        'unknown': sum(r.get('status') == 'UNKNOWN' for r in rows),
        'timeout': sum(r.get('status') == 'TIMEOUT' for r in rows),
        'model_limit': sum(r.get('status') == 'MODEL_LIMIT' for r in rows),
        'process_failure': sum(r.get('status') == 'PROCESS_FAILURE' for r in rows),
    }

def summarize_poison(rows):
    return {
        'cases': len(rows),
        'unsat': sum(r.get('status') == 'UNSAT' for r in rows),
        'sat': sum(r.get('status') == 'SAT' for r in rows),
        'unknown': sum(r.get('status') == 'UNKNOWN' for r in rows),
        'timeout': sum(r.get('status') == 'TIMEOUT' for r in rows),
        'process_failure': sum(r.get('status') == 'PROCESS_FAILURE' for r in rows),
    }

def run_gate(args):
    rng = random.Random(SEED)
    states = []
    for _ in range(8):
        state = tuple(rng.getrandbits(64) for _ in range(4))
        if not any(state):
            state = (1, 0, 0, 0)
        states.append(state)
    four_rows = []
    six_rows = []
    poison_rows = []
    for state in states:
        four = outputs(state, 4)
        six = outputs(state, 6)
        four_rows.append(run_case({
            'kind': 'positive', 'form': args.form, 'observed': four,
            'planted': list(state), 'max_models': args.max_models,
        }, args.positive_timeout))
        six_rows.append(run_case({
            'kind': 'positive', 'form': args.form, 'observed': six,
            'planted': list(state), 'max_models': args.max_models,
        }, args.positive_timeout))
    for i, state in enumerate(states):
        six = outputs(state, 6)
        poison_a = list(six)
        poison_b = list(six)
        poison_a[4] ^= 1 << ((7 * i + 3) % 64)
        poison_b[5] ^= 1 << ((11 * i + 5) % 64)
        for poisoned in (poison_a, poison_b):
            poison_rows.append(run_case({
                'kind': 'poison', 'form': args.form, 'observed': poisoned,
            }, args.poison_timeout))
    four_summary = summarize_positive(four_rows)
    six_summary = summarize_positive(six_rows)
    poison_summary = summarize_poison(poison_rows)
    positive_pass = all(
        r.get('status') == 'UNSAT' and r.get('planted_found') is True and r.get('all_replay') is True
        for r in four_rows + six_rows
    )
    poison_pass = all(r.get('status') == 'UNSAT' for r in poison_rows)
    try:
        package_version = importlib.metadata.version('pyboolector')
    except importlib.metadata.PackageNotFoundError:
        package_version = 'unknown'
    summary = {
        'backend': 'Boolector',
        'backend_version': package_version,
        'form': args.form,
        'seed': hex(SEED),
        'four_output_positive': four_summary,
        'six_output_positive': six_summary,
        'poisoned_six_output': poison_summary,
        'gate_pass': bool(positive_pass and poison_pass),
        'source_data_used': False,
    }
    print(json.dumps(summary, sort_keys=True), flush=True)
    return 0 if summary['gate_pass'] else 1

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--worker', action='store_true')
    parser.add_argument('--form', choices=('inverse-shift', 'simplified'), default='inverse-shift')
    parser.add_argument('--positive-timeout', type=float, default=60.0)
    parser.add_argument('--poison-timeout', type=float, default=30.0)
    parser.add_argument('--max-models', type=int, default=64)
    args = parser.parse_args()
    if args.worker:
        try:
            payload = json.load(sys.stdin)
            print(json.dumps(solve_worker(payload), sort_keys=True), flush=True)
            return 0
        except Exception as exc:
            print(json.dumps({'status': 'ERROR', 'error_type': type(exc).__name__}), flush=True)
            return 2
    if args.positive_timeout <= 0 or args.poison_timeout <= 0 or args.max_models < 1:
        parser.error('timeouts and max-models must be positive')
    return run_gate(args)

if __name__ == '__main__':
    raise SystemExit(main())
