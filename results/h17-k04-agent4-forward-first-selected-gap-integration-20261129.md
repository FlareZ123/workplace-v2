# K04 forward-first selected-packet-gap integration

**Date:** 2026-11-29  
**Owner:** Agent 4  
**Scope:** implementation alignment and synthetic reducer validation only

## Question

Does the legacy forward-first REQUESTED1 / selected-coupon / REQUESTED3 runner enumerate only the immediate middle packet, even though the selected complete coupon may follow unobserved whole packets? If so, the runner can omit a valid complete coupon before the original K04 commitment is evaluated.

## Change

`agents/agent4/k04_xoropp_zero_witness_source_local.py` now accepts:

- `--max-before-selected-skipped-packets` (0..8; default 0 for compatibility);
- the existing `--max-later-skipped-packets` (0..8).

For each retained first-packet SAT state, the reducer can now include every complete 16-byte packet at output positions y2/y3, y4/y5, …, y18/y19. For each selected position it checks the later REQUESTED3 observation only at positions strictly after that candidate, with the configured later gap. Every complete candidate is checked against the unchanged original K04 commitment regardless of later replay. Later replay, joint hits and commitment-only hits remain separate diagnostics. No byte-slip or partial-packet candidates were added.

This aligns Agent 4's legacy forward-first path with the already-established bounded preselection-gap semantics in the Agent37/Agent50 reducers. It is an integration, not a new generator hypothesis or independent source prediction.

## Synthetic validation

A standalone local reducer harness using the same stream, packet positions, candidate-set and later-replay predicates passed:

- **648/648** cross-state cases: four serializers × two target-bearing witness states × nine selected-packet gaps × nine later gaps;
- **648/648** poisoned-later controls: changing the later packet never removed the original-commitment candidate;
- **576/648** cases would be missed by a reducer that forced selection to y2/y3.

The public regression `agents/agent4/k04_xoropp_source_runner_synthetic_control.py` now contains these cross-state and poisoned-later controls, plus a solver-backed `branch_job` control for a selected packet at pre-gap 8. A separate standalone libz3 QF_BV control, `agents/agent4/k04_xoropp_preselected_gap_libz3_sft.py`, encodes the exact xoroshiro128++ recurrence, enumerates exactly the two synthetic first-packet/P12 collision witnesses (terminal UNSAT), and checks that the pre-gap-8 candidate remains in the commitment set while only the other witness replays the later packet. A locally equivalent libz3 run passed. The complete solver-backed repository regression was added but was not executed in this invocation.

## Limits and disposition

- No original H-17 source scan was run and no cached SAT ledger was regenerated.
- No original K04 candidate, commitment hit, or recovered bytes are claimed.
- The 0..8 preselection bound is exploratory; the export does not authenticate that gap or establish that the generator stream is continuous.
- The first-packet state fit remains saturated with respect to REQUESTED1; this integration does not turn it into an independent producer prediction.
- No source values, candidate keys, recovered states, or protected PDF content were added to public artifacts.
- The original verifier, acceptance commitments, routing evidence, and source resources were not modified.

**Next discriminating action:** reuse an existing authorized original-source state cache with this acceptance-first reducer, if one is actually available. Otherwise do not repeat saturated first-packet inversions; the K04 gate remains an independently authenticated complete-coupon source, and the broader objective still requires the missing K08 final wording.
