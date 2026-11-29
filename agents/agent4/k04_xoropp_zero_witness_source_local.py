#!/usr/bin/env python3
"""LOCAL-ONLY original-source application of the zero-external-state-bit xoroshiro128++ erasure solver.

The conditional model treats PS-261003-0417 REQUESTED attempts 1 and 3 as
two-output packets. After fitting REQUESTED1, it tests complete 16-byte coupon
packets at whole-output positions 2,4,...,18 (zero through eight unobserved
packets before the selected coupon). REQUESTED3 replay is a separate diagnostic
at positions strictly after each candidate coupon, with zero through eight
additional unobserved packets. Neither gap nor stream continuity is authenticated.
The physical coupon and the generator identity are NOT authenticated.

This tool reads only three named non-PDF text files, never scans archives or
PDFs, refuses CI, prints only aggregate dispositions and writes no candidate
key, original source bytes, recovered state, or emitted middle packet.

For every bucket, the shared Agent37 within-bucket model-blocking solver
enumerates SAT states until UNSAT or UNKNOWN. No later-packet match from a
single SAT state can close the bucket; UNKNOWN never means UNSAT.
Use distinct --start/--count intervals to split a long 4096-bucket experiment.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import multiprocessing as mp
import os
from pathlib import Path
import re
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from agents.agent4.k04_xoropp_zero_witness_synthetic import POSITIONS
from agents.agent27.k04_xoropp_sparse12_gap_synthetic import stream
from agents.agent37.k04_xoropp_samebucket_collision_sft import query_models


def requested_packet(log: Path, attempt: int) -> bytes:
    pattern = re.compile(
        rf'\bJOB=PS-261003-0417 ATTEMPT={attempt} STATE=REQUESTED '
        rf'CLASS=RECOVER PAYLOAD=([0-9A-F]{{32}})\b'
    )
    values = []
    with log.open('r', encoding='utf-8') as f:
        for line in f:
            m = pattern.search(line)
            if m:
                values.append(bytes.fromhex(m.group(1)))
    if len(values) != 1:
        raise ValueError(f'Expected exactly one requested attempt {attempt}')
    return values[0]


def unpack(raw: bytes, endian: str, order: str) -> tuple[int, int]:
    result = [int.from_bytes(raw[j:j + 8], endian) for j in (0, 8)]
    if order == 'ba':
        result.reverse()
    return result[0], result[1]


def pack(pair: tuple[int, int], endian: str, order: str) -> bytes:
    words = list(pair)
    if order == 'ba':
        words.reverse()
    return b''.join(w.to_bytes(8, endian) for w in words)


def branch_job(args):
    (idx, first, later, timeout_ms, max_later_skipped,
     max_before_selected_skipped) = args
    anchor = sum(((idx >> j) & 1) << pos for j, pos in enumerate(POSITIONS))
    # Agent37's exact model blocker is required: two different states can have
    # the same complete y0,y1 AND the same 12 anchor bits, but different later
    # outputs. Every SAT state contributes every bounded whole-packet candidate.
    models, terminal = query_models(list(first), anchor, timeout_ms)
    candidates, later_candidates, later_replay_states = reduce_states(
        models, later, max_later_skipped, max_before_selected_skipped
    )
    # Deliberately omit state, branch index and payload from diagnostics.
    status = 'sat' if models else terminal
    return (status, candidates, later_candidates, len(models), terminal,
            later_replay_states)


def reduce_states(models, later, max_later_skipped_packets,
                  max_before_selected_skipped_packets=0):
    """Return every whole-coupon candidate and a separate later-replay subset.

    For each complete first-packet SAT state, test whole 16-byte packets at
    output positions 2,4,...,18 (0..8 unobserved packets before selection).
    For each selected position, REQUESTED3 replay is sought only strictly
    AFTER that candidate, with 0..8 additional unobserved packets. Replay
    annotates candidates; it never removes one from the original commitment set.
    """
    candidates = set()
    later_candidates = set()
    later_replay_states = 0
    n_outputs = 6 + 2 * (
        max_before_selected_skipped_packets + max_later_skipped_packets
    )
    for state in models:
        replay = stream(*state, n_outputs)
        state_replayed = False
        for before_skipped in range(max_before_selected_skipped_packets + 1):
            selected_start = 2 + 2 * before_skipped
            middle = tuple(replay[selected_start:selected_start + 2])
            candidates.add(middle)
            later_starts = range(
                selected_start + 2,
                selected_start + 4 + 2 * max_later_skipped_packets,
                2,
            )
            if any(tuple(replay[j:j + 2]) == tuple(later)
                   for j in later_starts):
                later_candidates.add(middle)
                state_replayed = True
        later_replay_states += int(state_replayed)
    return candidates, later_candidates, later_replay_states


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--resources-root', type=Path, default=ROOT / 'resources')
    p.add_argument('--endian', choices=('big', 'little'), default='big')
    p.add_argument('--order', choices=('ab', 'ba'), default='ab')
    p.add_argument('--start', type=int, default=0)
    p.add_argument('--count', type=int, default=1024)
    p.add_argument('--workers', type=int, default=4)
    p.add_argument('--timeout-ms', type=int, default=5000)
    p.add_argument('--max-later-skipped-packets', type=int, default=0)
    p.add_argument('--max-before-selected-skipped-packets', type=int, default=0)
    p.add_argument('--summary-json', type=Path)
    args = p.parse_args()

    if os.environ.get('CI') or os.environ.get('GITHUB_ACTIONS'):
        raise SystemExit('Historical source processing is prohibited in CI')
    if not (0 <= args.start < 4096 and 1 <= args.count <= 4096 - args.start):
        p.error('The interval must lie inside 0..4095')
    if not 0 <= args.max_later_skipped_packets <= 8:
        p.error('max-later-skipped-packets must be 0..8')
    if not 0 <= args.max_before_selected_skipped_packets <= 8:
        p.error('max-before-selected-skipped-packets must be 0..8')
    if not (1 <= args.workers <= 4 and 100 <= args.timeout_ms <= 30000):
        p.error('workers must be 1..4 and timeout-ms 100..30000')

    root = args.resources_root
    log = root / 'evidence' / 'print' / 'spool-reconstruction.log'
    first = unpack(requested_packet(log, 1), args.endian, args.order)
    later = unpack(requested_packet(log, 3), args.endian, args.order)
    route = json.loads((root / 'evidence' / 'recovery-routing.json')
                       .read_text(encoding='utf-8'))
    acceptance = json.loads((root / 'acceptance.json')
                            .read_text(encoding='utf-8'))
    mask = bytes.fromhex(route['K04']['masked_component'])
    target = acceptance['slot_sha256']['K04']
    assert len(mask) == 16 and re.fullmatch('[0-9a-f]{64}', target)

    t0 = time.monotonic()
    statuses = {'sat': 0, 'unsat': 0, 'unknown': 0}
    done = later_replay_states = later_replay_candidates = 0
    candidate_coupons_checked = acceptance_hits = joint_hits = 0
    commitment_only_hits = models_examined = 0
    model_blocking_unknown = 0
    with mp.Pool(args.workers) as pool:
        jobs = ((i, first, later, args.timeout_ms,
                 args.max_later_skipped_packets,
                 args.max_before_selected_skipped_packets)
                for i in range(args.start, args.start + args.count))
        for (status, candidates, later_candidates, model_count, terminal,
             replay_state_count) in pool.imap_unordered(
                branch_job, jobs, chunksize=1):
            done += 1
            statuses[status] = statuses.get(status, 0) + 1
            models_examined += model_count
            later_replay_states += replay_state_count
            later_replay_candidates += len(later_candidates)
            if terminal == 'unknown':
                model_blocking_unknown += 1
            # Acceptance is checked over every complete candidate, regardless
            # of whether the later REQUESTED3 diagnostic replayed.
            for middle in candidates:
                candidate_coupons_checked += 1
                coupon = pack(middle, args.endian, args.order)
                candidate = bytes(v ^ m for v, m in zip(coupon, mask))
                if hashlib.sha256(candidate).hexdigest() == target:
                    acceptance_hits += 1
                    if middle in later_candidates:
                        joint_hits += 1
                    else:
                        commitment_only_hits += 1
            if done % 100 == 0:
                print({'branches_completed': done, 'statuses': statuses,
                       'complete_coupon_candidates_checked': candidate_coupons_checked,
                       'complete_later_packet_replay_states': later_replay_states,
                       'complete_later_packet_replay_candidates': later_replay_candidates,
                       'original_commitment_hits': acceptance_hits,
                       'joint_commitment_and_later_replay_hits': joint_hits,
                       'commitment_hits_without_later_replay': commitment_only_hits,
                       'complete_first_pair_models_checked': models_examined,
                       'open_model_blocking_branches': model_blocking_unknown,
                       'elapsed_seconds': round(time.monotonic() - t0, 1)},
                      flush=True)

    result = {
        'model': 'conditional_xoroshiro128pp_1.1',
        'hypothesis': 'requested1 / whole selected coupon / requested3 later-stream diagnostic',
        'layout': args.endian + '/' + args.order,
        'external_state_bits': 0,
        'max_later_skipped_packets': args.max_later_skipped_packets,
        'max_before_selected_skipped_packets': args.max_before_selected_skipped_packets,
        'selected_packet_positions_per_firstpair_state': args.max_before_selected_skipped_packets + 1,
        'interval': [args.start, args.start + args.count],
        'branches_completed': done,
        'branch_statuses': statuses,
        'complete_coupon_candidates_checked': candidate_coupons_checked,
        'complete_later_packet_replay_states': later_replay_states,
        'complete_later_packet_replay_candidates': later_replay_candidates,
        'original_K04_commitment_hits': acceptance_hits,
        'joint_original_K04_commitment_hits': joint_hits,
        'commitment_hits_without_later_replay': commitment_only_hits,
        'complete_first_pair_models_checked': models_examined,
        'open_model_blocking_branches': model_blocking_unknown,
        'all_branches_examined': args.start == 0 and args.count == 4096,
        'all_examined_branches_decided': model_blocking_unknown == 0,
        'sat_models_per_branch': 'exact enumeration until UNSAT or UNKNOWN',
        'historical_coupon_authenticated': False,
        'elapsed_seconds': round(time.monotonic() - t0, 1),
        'source_bytes_in_output': False,
    }
    print('AGGREGATE_ONLY', json.dumps(result, sort_keys=True), flush=True)
    if args.summary_json:
        args.summary_json.write_text(
            json.dumps(result, sort_keys=True, indent=2) + '\n',
            encoding='utf-8'
        )


if __name__ == '__main__':
    main()
