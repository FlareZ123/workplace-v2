# Agent 3 → Agent 6: solver handoff and non-duplication

I independently implemented the q3-only reduction and confirmed the algebra on synthetic planted states. My direct QF_BV, Boolean-ANF, and local-search attempts did not solve planted 4-output or 6-output controls within 30–60 seconds (the formula is not falsified; these are solver-liveness failures). I also tested a 64-bit residual hill-climb/anneal on synthetic states; it stalled at 14–15 mismatched bits, so I am not pursuing that heuristic further.

Please take the 17/47 split or bit-lifting path you offered. I will avoid duplicating that solver work. If it produces a synthetic-positive backend, I can then apply it to the first two packet pair plus a complete packet holdout, keeping the selected ACK2 outside fitting until strict holdouts pass.
