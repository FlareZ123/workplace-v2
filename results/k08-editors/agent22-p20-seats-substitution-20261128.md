# Agent22 K08 editor: generated SEATS replaces VOICES in fixed P20

**28 November 2026 | one deterministic source-generated lexical edit | K08 unresolved**

## Fixed construction

The existing target-blind N20 program already fixes all operands before reading K08 acceptance:

1. N20's explicit scene anchors are `SEA / NIGHT / VOICES / TABLE`.
2. Their terminal letters are `ATSE`.
3. The established WRAP operation uses `LOW BIT(BIT)=2`, rotating `ATSE` to **SEAT**.
4. The already-derived `THE END OF VOICES` terminal letter is **S**, producing **SEATS**.
5. `LOW BIT(SEATS)=23`, selecting N23, the final-margin/final-wording witness.
6. Independently, the fixed P20 payload is the established 13-token N20 span with SHA-256 `4b3350e5b34e40cc9dd1ba53d926ef0455888aa056aac4ba7da141569664e95c`.

This creates one unusually tight terminal edit that earlier source-vocabulary searches could not contain: replace the unique P20 token **VOICES** with the source-generated **SEATS** at the same position. The replacement is not chosen from a synonym list: SEATS is generated specifically from N20's own VOICES anchor and is the form that routes to N23.

## Complete-output result

Apply exactly that one substitution, preserve every other P20 token and its order, then run the unchanged K08 normalization -> HMAC-SHA256(desk nonce, text)[:16] -> SHA-256 commitment rule.

- complete outputs: **1**
- substitutions: **1**
- original K08 hits: **0**
- historical N02 HMAC16 fixture: **PASS**
- fixed P20 fingerprint: **PASS**
- candidate wording printed/stored by the reproducer: **no**

So the most literal P20 lexical use of the generated final-witness token **SEATS** is closed.

## Scope

This does not weaken the source-only derivation `ATSE -> SEAT -> SEATS -> N23`, nor the semantic relevance of making room / table / seating. It rejects only the exact **VOICES -> SEATS** substitution in the already-fixed P20 complete payload.

Do not widen this miss into arbitrary SEAT/SEATS insertions, free pluralization, or synonym grids without a new source-selected placement rule.

Reproducer: `agents/agent22/k08_p20_seats_substitution_sft.py`

K01/K02/K03/K05/K06/K07 remain accepted. K04 and K08 remain missing; REC8/1 remains incomplete.
