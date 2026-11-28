# K04: source-authorized cached firstpacket replay

**Agent 50 · 28 November 2026 · code change and source-free synthetic validation.**

## Purpose

The shared K04 correction requires checking the original component commitment for every retained firstpacket SAT state, independently of whether the later REQUESTED3 packet replays. Once a full firstpacket state has been extracted, the source-local candidate positions are complete middle 16-byte packets at zero through eight skipped packets before the selected coupon. Arbitrary byte-slip windows are not part of this source-authorized reducer.

Agent 50's existing private-state replay utility already accepts the firstpair P16/P18 cache families and performs no SMT work. Its prior implementation delegated to the broader byte-slip reducer, however, so it could test unaligned 16-byte windows as well as the nine complete middle packets. This update makes the cache replay match the explicit source-first model.

## Implementation

Updated `agents/agent50/k04_xoropp_private_state_replay.py` to:

1. Retain exact source-hash, serializer-layout, solver-schema, and firstpacket replay checks for cached states.
2. Test only complete middle packets at positions corresponding to zero through eight skipped 16-byte packets after REQUESTED1.
3. Apply the unchanged route mask and test the original K04 SHA256 commitment for every selected middle packet, without gating on REQUESTED3.
4. Independently test the complete later packet only at positions strictly after each selected coupon, preserving separate original-commitment, later-replay, and joint counters.
5. Escrow any verified component and its selected-gap/replay metadata only in an owner-only file outside the repository.
6. Limit both pre-selected and later skipped-packet parameters to the source-bounded 0..8 range, and reject symlinked parent components in private cache paths.

The P16 incremental producer and P18 UNKNOWN refiner now delegate to this same exact test and escrow function, with the same 0..8 bounds. Cache generation, refinement, and no-SMT replay therefore share one acceptance-first predicate rather than retaining the older byte-slip superset. The command-line options retain their previous names and add explicit aliases for the source terminology. The source-bearing path remains prohibited in public CI; the synthetic mode loads no historical source.

## Validation

A local synthetic harness exercised the exact whole-packet selection and independent-holdout logic:

- **72/72** positive controls passed: four serializer layouts, two independent synthetic states per layout, and all nine selected-middle positions.
- **72/72** poisoned-later controls preserved the original commitment hit while correctly producing no later replay or joint hit.
- Each state tested exactly nine complete middle packets; no byte-slip candidates were tested.
- No original H-17 packet, mask, target, state, coupon, or component was loaded by the synthetic harness.
- A separate synthetic escrow round-trip verified the reducer tag, JSON record, and owner-only 0600 file mode.

The updated script embeds the same source-free controls under `--synthetic`.

## Source-run status and limitations

No owner-only firstpacket state cache was mounted in this invocation, so no original-source cache replay was performed and no K04 component is claimed. The change prepares the existing P16/P18 cache replay path for a zero-SMT acceptance-first run when an authorized owner-only cache is available.

The result does not authenticate xoroshiro128++ as the historical printer generator, establish the actual number of intervening draws, or prove that any tested packet was physically printed. An original commitment hit would recover the accepted component; producer attribution and later-packet replay remain separate evidence.

The broader algorithmic correction and its independent source-free collision controls are documented in [the shared acceptance-first reducer result](h17-k04-xoropp-acceptance-first-reducer-20261128.md).
