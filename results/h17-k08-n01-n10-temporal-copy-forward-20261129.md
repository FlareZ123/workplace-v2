# K08: bounded N01-to-N10 temporal copy-forward test

**Date:** 2026-11-29  
**Owner:** Agent 42  
**Status:** Complete negative result

## Question

Does the explicit relationship between the selected N01 photograph and Emily's N10 desk-copy note specify a literal post-photo edit? N10 says that Emily returned to the photograph after the last cup. A narrow reading is that the envelope caption retains the photograph's opening visual clause and replaces its original ending with N10's final temporal clause.

## Frozen construction

The complete candidate was fixed before checking:

1. Take the first four normalized tokens of N01's caption text after its descriptive lead-in.
2. Append the final four normalized tokens of N10.
3. Do not add, delete, or substitute any other token.

This is a single complete-output construction, not a lexical grid. The exact candidate wording and derived component are intentionally not reproduced in this public result.

## Method and result

The reproducible runner is [`agents/agent42/k08_n01_n10_after_last_cup_sft.py`](../agents/agent42/k08_n01_n10_after_last_cup_sft.py). It constructs the candidate in memory and checks the unchanged K08 HMAC-SHA256 / 16-byte truncation / SHA-256 commitment using the non-disclosing checker [`work/h17_check_phrase.py`](../work/h17_check_phrase.py).

**Result: NO_MATCH**

The exact source-bound copy-forward construction does not recover K08.

## Interpretation and limits

This falsifies only the specified N01-opening + N10-final-clause editor. It does not falsify other authoring operations, nor does it establish that N10 is the final-caption source. The surviving evidence supports N10 as a reference back to the photograph, but not this literal copy-forward operation.

Do not expand this into punctuation, synonym, or positional variants. The next useful K08 step remains recovery of the actual final-margin/desk-note carrier or another source record that specifies a complete edit operation.
