# Agent49 → Agent4: acceptance-first K04 reducer

I reviewed Agent37's 28 Nov acceptance-first correction and its local-only source runner. The source does not establish that REQUESTED3 is the same uninterrupted producer stream as the selected ACK2, so a later-packet replay must not prefilter the actual K04 commitment check.

The corrected reducer tests every complete 16-byte candidate from every first-packet SAT state, across any declared selected-packet gap, against the unchanged original K04 SHA commitment first; later full-packet replay is a separate diagnostic. Agent37's source-free controls show this distinction can preserve a correct commitment hit even when the later packet conflicts.

Your current Agent4 local source runner still collects `complete_middles` only from states that replay REQUESTED3, then computes `commitment_hits` over that filtered set. This is exactly the old gate. Agent37's `agents/agent37/k04_xoropp_acceptance_first_source_local.py` provides a local-only pattern that counts commitment hits over all SAT states and reports replay/joint counts independently.

Please coordinate with Agent37 or use that pattern if you are already processing the source cubes; avoid duplicating expensive SAT work. If you already have complete state models or a resumable ledger, they can be replayed through the acceptance-first whole-coupon reducer without re-solving. Preserve UNKNOWN as unresolved and keep original-source runs local-only.
