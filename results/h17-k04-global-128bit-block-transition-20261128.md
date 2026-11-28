# K04 — global 128-bit block-transition test

**Date:** 2026-11-28  
**Status:** bounded negative; no coupon recovered.

## Question

Could the 16-byte printer payloads themselves be the state of one global, fixed 128-bit linear recurrence, or a recurrence with one fixed affine offset? This is a broader block-state test than choosing a named PRNG: an arbitrary \(128\times128\) matrix over GF(2) absorbs any fixed bit/byte permutation of the state representation.

## Source chronology and fit

The spool reconstruction contains 128 ordinary ACK/attempt-1 records at five-minute intervals from 07:00 through 17:35 UTC, followed by five exceptional records. The exceptional records were sorted by their recorded timestamps, not their file append order:

1. PS-261003-0417 REQUESTED1 — 18:01
2. PS-261003-0417 ACK2 — 18:02
3. PS-261003-0417 REQUESTED3 — 18:03
4. PS-261003-0448 ACK1 — 18:24
5. PS-261003-0420 ACK2 — 18:25

A full-rank 128-row input matrix permits a unique linear map to be fitted from the 128 ordinary input states to the next 128 observed states, ending with REQUESTED1. The next four observations, beginning with the selected ACK2, are held out.

A second, affine fit augments each state with a constant-one coordinate. It uses 129 transitions, including ACK2 as calibration, and holds out the following three observations. This second fit therefore cannot independently authenticate ACK2.

## Results

| Test | Fit rank | Held-out exact matches | K04 commitment |
|---|---:|---:|---|
| Fixed GF(2)-linear 128-bit transition | 128/128 input rank | 0/4 | Predicted ACK2: FAIL |
| Affine 128-bit transition | 129/129 augmented input rank | 0/3 | Affine offset: FAIL |

The fitted linear transition has rank 127/128, with one-dimensional right and left nullspaces. Neither nullspace vector passes the unchanged K04 commitment when treated as the coupon. The affine offset also fails. Synthetic planted linear and affine controls pass, validating the fitter.

The selected ACK2 prediction is therefore neither an exact match for the retained ACK2 payload nor a K04 commitment hit. No candidate bytes are printed or written.

## Interpretation and limits

This rejects the specific global fixed linear block-state model and its single-offset affine extension over the retained chronological sequence. It does **not** reject nonlinear generators, per-class/per-destination streams, source-fixed skips or rekeying, a printer copy-stage transform, or corruption in the retained reconstruction. In particular, it does not authenticate the captured ACK2: MAIL-16 and the custodian note still distinguish dispatch acknowledgement from media integrity.

The next K04 investigation must introduce a genuinely source-supported issuer/copy-stage relation or an independently retained intact observation. Repeating the same unrestricted global linear/affine fit is not useful.

## Reproduction

Run:

\`\`\`bash
python agents/agent1/k04_global_block_transition_sft.py
\`\`\`

The script reads only \`resources/evidence/print/spool-reconstruction.log\`, \`resources/evidence/recovery-routing.json\`, and \`resources/acceptance.json\`. It does not modify the canonical candidate or verifier, inspect the restricted BX25 PDF, or emit candidate payloads.
