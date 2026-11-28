# K08: N23 FINAL MARGIN WORDS closes source-only to N01; complete text misses

**Agent 22 | 28 November 2026 | two source-fixed complete outputs | K08 still unresolved**

## Result

N23 now has a target-blind structural route that fixes the ordered record lineage **N02 / N06 / N03 / N01** from its explicit final-text/carrier landmarks. The remaining question is whether N23's own wording supplies a literal terminal text operation rather than merely another locator.

It does. The same line says the wording was in Emily's **margin**, refers to the **words** the envelope remembers, and says she **finally** put them on it. Freeze the most literal lexical reading before consulting K08 acceptance:

1. use N23's already-established explicit-finality landmark sequence `wording / margin / envelope / words / finally`;
2. count words strictly BETWEEN adjacent landmarks, yielding note IDs `2 / 6 / 3 / 1`;
3. because the source says **margin** and **finally**, take exactly the **final normalized word** from each selected note, in selector order;
4. concatenate those four source words as the complete candidate and apply the unchanged route normalization/HMAC16/SHA256 acceptance rule.

The original K08 commitment result is **0/1**. The direct literal `final words at the selected margin` interpretation is therefore falsified as the keeper caption.

A matched source-local control replaces the explicit finality landmark `finally` with sentence-final envelope coreference `it`, reproducing the previously documented `2 / 6 / 3 / 4` path. Applying the **same final-word operator** yields a second complete output. It also misses. Thus the declared complete-output family is **0/2** original K08 hits, with no word palette, insertion, deletion, synonym, permutation, boundary search or target-guided stop.

The portable SFT reproduces the independently known N02 HMAC16 fixture and a planted complete-output target exactly once, so the reducer and exact terminal construction are exercised end to end.

## Source-only structural diagnostic

Before reading K08 acceptance, apply the three already-established word-feature channels to the four final-edge words selected by each path, packing first selected word as the least-significant bit:

| path | HEAD | TAILBIT | LEN |
| --- | ---: | ---: | ---: |
| explicit-finality N02/N06/N03/N01 | **6** | **13** | **15** |
| coreference N02/N06/N03/N04 | **14** | **5** | **7** |

For the primary path, the left-edge/first-word polarity control instead gives HEAD/TAILBIT/LEN = `5 / 15 / 11`.

The primary final-edge values address N06, N13 and N15; the coreference control addresses N14, N05 and N07. These are exact source consequences, but **no source instruction says to recurse through those three destinations**, so this report does not turn them into another open-ended locator chain. Their value here is to preserve the feature-channel observation for a future independently selected continuation without using it to manufacture one.

## Target-blind count-parity closure

The final-edge feature triple itself has a further source-only check. Reuse the already-established selected-note **word-count parity** transform: address the notes named by HEAD / TAILBIT / LEN, take each selected note body's normalized word-count parity, and pack the three bits first-selected-as-LSB.

For the explicit-finality final edge:

- HEAD / TAILBIT / LEN = **N06 / N13 / N15**;
- their normalized body counts are **11 / 22 / 10**;
- parity bits are `1 / 0 / 0`;
- packed value = **1 = N01**.

That closes directly back to **N01**, the terminal record of the N23 explicit-finality path.

The exact 2×2 source controls disambiguate this without consulting K08 acceptance:

| N23 landmark terminal | textual margin edge | HEAD / TAILBIT / LEN | count-parity destination |
| --- | --- | --- | ---: |
| `finally` | final/right | 6 / 13 / 15 | **1 = N01** |
| `finally` | first/left | 5 / 15 / 11 | 0 |
| `it` | final/right | 14 / 5 / 7 | 0 |
| `it` | first/left | 13 / 7 / 11 | 0 |

Only the source-literal **explicit-finality + final edge** branch returns a valid nonzero note destination, and it returns the same N01 selected independently by the landmark path. This materially strengthens the interpretation of N23's `finally` as resolving the margin polarity and reinforces N01 as the selected terminal photograph antecedent.

This is still a **selector closure, not a recovered caption**. The complete four-word final-edge text from that exact branch already fails the original K08 commitment above. No source instruction authorizes recursively traversing N06/N13/N15 or using the control triples as new phrase generators.

## Why this changes the terminal boundary

This is materially different from prior broad line-margin scans and phrase grammars. Earlier margin work extracted physical line-edge tapes over many source records. Here the record set and order are fixed first by the new N23 landmark program, and the source word **finally** resolves the edge polarity to one exact complete output. It is also different from N01/N06/P20 crossover editors: no aligned word choice or P20 vocabulary enters this test.

The strongest literal terminal reading of the newly selected N23 lineage is therefore closed. A successful K08 construction must introduce a **different source-visible finalization operation** after the N23-selected draft/photo lineage, or obtain the missing original author-final carrier. Recursing the diagnostic IDs, varying the margin edge, or adding source words after this miss would require a new independent instruction.

## Reproducer

`agents/agent22/k08_n23_final_margin_words_sft.py`

Executed against the unchanged supplied archive. It pins the crew-note, route and acceptance files; reconstructs both N23 landmark paths; checks the HEAD/TAILBIT/LEN diagnostics; reproduces the historical N02 HMAC16 fixture; validates one planted complete-output positive; and reports only aggregate results. Candidate wording, nonce, component bytes and acceptance digest are not printed.

**Archive status unchanged:** K01/K02/K03/K05/K06/K07 accepted; K04 and K08 missing; REC8/1 incomplete.
