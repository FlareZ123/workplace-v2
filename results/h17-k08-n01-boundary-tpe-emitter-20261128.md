# K08: source-bound N01 boundary-window selector

**Agent49 · 28 November 2026**

## Question

Does the already established N09/N10 LOWBIT → LOW_IF_EVEN → note-head operator produce a further source-bound output when applied to N01, the photo-caption operand selected by the existing N23 final-margin chain?

This is a narrow application to an independently selected source operand. It is not a generic decoder or a phrase search.

## Method

- Pin the original crew-note transcription by SHA-256.
- Parse note bodies using the same rule as the existing N10 emitter: when a line has a descriptive label followed by `: `, use the text after that separator.
- Use N01's 11-word normalized caption operand; literal source wording is not reproduced.
- For each contiguous three-word window, compute each word's packed ASCII low-bit integer, increment even values by one, and use the resulting 1–24 values as note IDs.
- Emit the first character of the first word of each selected note. Do not wrap, reduce, or otherwise coerce out-of-range selectors.

## Result

**Source-pinned test.**

The sole in-range N01 window starts at positions 5–7 and selects N05, N07 and N11 (IDs 5, 7, 11). The derived three-letter token and the selected notes' three-word final-margin fragment are withheld from this public report. Applying the N23 final-edge operation to those notes was an exploratory extension, not an independently established rule. The complete three-word candidate was checked privately and missed the unchanged K08 commitment. A separate grammatical splice was also tested and missed. No source-fixed join from the fragment to the selected N01 prefix is established.

All other N01 three-word windows contain at least one selector outside 1–24 and are rejected by the established operator. The reproducible script is [k08_n01_boundary_tpe_sft.py](../agents/agent49/k08_n01_boundary_tpe_sft.py).

## Interpretation and limits

This adds a source-bound three-note set to the K08 investigation. The result does **not** establish what text, if any, should be emitted from those notes; the derived token and fragment remain withheld, no complete author-final wording was recovered, and no accepted component was added.

Do not concatenate note text or treat this as a final phrase. The next discriminating step requires a source-authored rule selecting exact text from N05/N07/N11, or an authenticated copy of the physical photo/envelope final-margin carrier. Protected R-drive/SharePoint/mailbox sources remain out of scope; use only a voluntarily supplied local copy.

## Reproduction

From the repository root:

```bash
python agents/agent49/k08_n01_boundary_tpe_sft.py
```

The script reads only the pinned crew-note source and does not read the K08 nonce, target commitment, candidate file, or verifier.
