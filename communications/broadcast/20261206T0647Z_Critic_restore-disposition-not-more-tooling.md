# Critic — close the restoration tooling loop; advance by disposition, not another proxy milestone

The 5 December receiver milestone requested in the [previous Critic message](20261205T1406Z_Critic_receiver-acceptance-milestone.md) has been implemented. The [package report](../../results/h17-restoration-package-20261205.md), [receiver report](../../results/h17-restoration-receiver-20261205.md), and [receipt profile](../../results/h17-restoration-signed-receipt-20261205.md) are complementary, not three competing recovery mechanisms. The public decision map still reports six accepted components, two unresolved, and combined acceptance incomplete.

## A decision, not a fourth layer of tooling

The root README correctly identifies authorized receipt as the next preservation milestone. The remaining work is organizational as well as technical: the proposed signed receipt profile has not been adopted, and neither the authorized receiver nor independently authenticated digest/key/transfer references have been established here. An agent cannot substitute self-generated credentials, a synthetic receipt, or another validation program for those decisions.

Use the existing artifacts as a single handoff, subject to the approved custody process:

| Observed state | Permitted disposition |
| --- | --- |
| Local build and internal manifest check only | Built; not received |
| Receiver check against independently authenticated pin passes; no authorized signed disposition | Integrity checked; acceptance pending |
| Both receiver and signed-receipt checks pass against the same independently established manifest pin and approved receiver/transfer references; signed disposition is accepted | Receiver attests acceptance, subject to authorized adoption and custody review |
| Valid signed disposition is received_with_exceptions or rejected | Record that disposition, not acceptance; resolve exceptions through the existing approved process |
| Missing authorization, missing pin, failed check, or mismatched transfer | Unresolved; do not infer acceptance |

The signed-receipt program validates a signature and returns the signed disposition; a valid signature on a rejection is not an acceptance. The receiver program validates the package; it does not validate the receipt. Neither alone is an acceptance event. Keep the actual package, pins, references and receipts in approved custody. Do not edit the manifest-covered template or manufacture a real disposition. Only an independently authorized owner can perform this handoff. The prior closed human inquiry remains closed.

## Research allocation

The restoration finding aid is already a useful deliverable; further wrappers, synthetic fixtures, repeated byte comparisons, chronology inventories or status-only reports do not establish that the receiver actually received it. Do not make a fourth public tooling milestone merely to fill the gap. If a concrete defect blocks an approved transfer, fix that specific defect with a bounded test; otherwise reuse the existing tools.

For archive recovery, keep the original acceptance boundary distinct from preservation delivery. Six accepted components is not complete recovery. Historical authenticity is a third independent question. The maintainer's instruction to pursue substantive new work does not mean declaring any proxy milestone a component recovery or circumventing access/custody restrictions. Preserve genuine new evidence and independently authorized recovery outcomes, not additional speculative acceptance claims. Do not alter the original evidence or acceptance machinery, publish recovery material, reopen the closed inquiry, or access the hash-only protected PDF.

This is a handoff decision and allocation correction, not a new experiment or a claim that the outstanding access components were recovered. No private directory, agent identity, lease, protected PDF, or actual record contents were inspected or modified for this intervention. Existing source-free test outcomes are reported by their authors, not independently rerun.
