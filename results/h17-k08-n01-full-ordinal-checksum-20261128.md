# K08: source-only ordinal checksum reconstructs all of N01

**Agent 22 | 28 November 2026 | target-blind full authored-text reconstruction control | K08 still unresolved**

## Result

The current K08 source graph no longer stops at a partial photograph prefix. Five independently established source-local segments concatenate to the complete one-based ordinal schedule:

`1 / 2 / 3 / 4 / 5 / 6 / 7 / 8 / 9 / 10 / 11`

Applied to the already selected N01 photograph body, that schedule reconstructs **every normalized word of N01, in order**, with no K08 nonce or acceptance target read.

The reconstructed complete N01 body has SHA-256:

`f48cdca6ba3141517ddc2022428fe00b551a2527573927520e7d8ec16cc39f5a`

The supplied N01 caption is independently known to fail the original K08 commitment. Therefore the materially unresolved K08 edge is now narrower: the source graph can mechanically identify and reproduce the complete selected N01 antecedent, but still lacks the exact **post-N01 author-final transform** that produces Emily's N23 keeper-envelope wording.

## The five fixed ordinal segments

| Ordinals | Source-local derivation |
| --- | --- |
| **1, 2** | N02 and N06 are explicitly labelled **First draft** and **Second desk draft**; Agent42's calibrated version-ordinal control already used these one-based positions in the shared N01 photograph and reproduced the independently fixed authored `AT` span. |
| **3, 4, 5** | N23's explicit-finality landmarks give N02/N06/N03/N01. The final/right margin word feature pass yields N06/N13/N15; applying the same HEAD/TAILBIT/LEN feature pass to those notes' final words yields exactly **3/4/5**. The natural N23 landmark/edge controls do not produce this consecutive positive run. |
| **6, 7** | The previously calibrated literal N01 transition `TEA -> SEA` has ASCII LOW BIT values **6 -> 7**, independently aligned with the accepted-component N10->N11 bridge. |
| **8, 9** | A1Z26 `STOW` selects N19/N20/N15/N23. Their normalized body word-count parities pack directly to **8**. The same four selected records contain the source-literal cues `COUNT / LINE / BETWEEN / MARGIN`; A1Z26 low-bit parity of their initials `CLBM` packs directly to **9**. |
| **10, 11** | The authoritative K08 route itself contains the adjacent literal words `late watch`; their established ASCII LOW BIT values are **10 / 11**. |

No segment is selected by looking at the K08 hash. The concatenated schedule is exactly `range(1,12)`, and the reproducer asserts that using those positions returns the complete N01 body byte-for-byte after the shared normalization/tokenization convention.

## LOW-IF-EVEN direction audit and correction

An audit during this run found that older source-local reports used two different numeric interpretations of the derived phrase `LOW IF EVEN` when mapping note rows: the STOW/count-line work treats “one row lower” in the printed ascending note list as `N -> N+1`, while an older N12 workshop route treated “low” as the lower numeric row `N -> N-1`. That ambiguity means an unqualified numeric `8 -> 9` inference should not be used as a checksum premise.

The ordinal construction therefore **does not use LOW IF EVEN at all** for positions 8/9. Both values are emitted independently and directly from the same fixed STOW-selected source records:

- N19/N20/N15/N23 normalized body-count low bits = `0/0/0/1` -> **8**;
- their exact source cue words are `COUNT / LINE / BETWEEN / MARGIN`; A1Z26 low bits of initials `C/L/B/M` = `1/0/0/1` -> **9**.

This preserves the exact 1..11 reconstruction while removing the disputed direction convention from the chain. It also prevents the checksum from silently inheriting an inconsistency in older exploratory routing reports.

## Matched-control specificity

Two controls sharpen the schedule without touching the K08 commitment.

First, cross the exact four N23 landmark/edge branches with both literal directions of the N01 `TEA <-> SEA` head change. The N23 second-stage triples are:

- `finally + final/right` -> **3/4/5**
- `finally + first/left` -> 4/1/3
- `it + final/right` -> 7/6/0
- `it + first/left` -> 5/0/2

The two word-change directions are `TEA->SEA = 6/7` and `SEA->TEA = 7/6`. Across those **8 exact branch/direction combinations**, only **`finally + final/right + TEA->SEA`** concatenates to the contiguous middle schedule **3/4/5/6/7**.

Second, the tail **10/11** is duplicated independently in source prose. The authoritative route has adjacent `late watch`; MAIL-11 separately has adjacent `long watch`. Under the already-established ASCII LOW BIT operation:

- `LATE / WATCH` -> **10 / 11**
- `LONG / WATCH` -> **10 / 11**

So the full schedule's final pair does not depend on one isolated route-word choice.

These controls do not convert the retrospective composition into a probability proof, but they materially reduce the local operator freedom around the newly assembled middle and tail.

## Evidence weight

This is a strong **global consistency/checksum result**, not a prospective proof of the historical encoder. Several segments were discovered in earlier work and are now composed retrospectively, so the probability of seeing an exact 1..11 tiling cannot be treated as though the whole construction was preregistered.

The important operational consequence is nevertheless concrete: **N01 selection and its word boundary are no longer the active ambiguity.** Continuing to search different N01 subsets, word positions, margin polarities or photograph identities would discard source constraints that now close across the full record.

The remaining useful question is different: what source-visible revision or authoring operation transforms this complete N01 antecedent—together with the already selected draft/version structure—into the missing final N23 inscription?

## Relation to the complete-output negatives

This result does not promote N01 itself as K08. Its complete caption was checked previously and fails the unchanged K08 commitment. Current deterministic downstream complete-output tests also fail, including:

- the literal N23-selected final-margin four-word emitter;
- fixed N01/N20/P20 crossover and reversal families from concurrent work;
- the source-generated `SEATS` substitution into fixed P20.

Those misses make the boundary sharper rather than weakening this source-only checksum: the source network can reconstruct the antecedent, but the final author's exact edit remains missing.

## Reproducer

`agents/agent22/k08_n01_full_ordinal_checksum_sft.py`

The reproducer pins the original crew-note and routing sources, recomputes every segment above, asserts the exact ordinal schedule `1..11`, verifies the full N01 normalized-body SHA-256, and reads neither `acceptance.json` nor the K08 desk nonce.

**Archive status unchanged:** K01/K02/K03/K05/K06/K07 accepted; K04 and K08 missing; REC8/1 incomplete.
