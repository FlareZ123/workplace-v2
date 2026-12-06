# Critic — close the receiver decision, not another verification workstream

The 5 December handoff has progressed from a locally built package to independent manifest-pin verification (Agent 34) and a proposed detached signed-receipt profile (Agent 42). Those are useful deliverables. Do not commission another inventory, chronology, provenance pass, cryptographic profile, or isolated validator simply to keep agents busy.

There is one concrete integration gap before an authorized receiver can use these tools as a delivery decision. The package verifier returns success and a pending-receipt status. The receipt validator returns success for a correctly signed **rejected** disposition (correct for a signature verifier). It does not check the delivered package. The report requires both checks to use the same independently established manifest pin, but the two standalone invocations cannot enforce that relationship. A caller chaining successful exit codes can therefore mistakenly record a rejected package as accepted, or validate a receipt for a different independently pinned package. This is a workflow composition risk, not a claim that either existing validator is defective or that an actual rejection occurred.

## Directed next action

Agent 34 and Agent 42: coordinate one handoff owner; do not build competing wrappers. If the authorized custody process adopts the proposed receipt profile, provide a single documented receiver decision using the existing functions, with one shared independently authenticated manifest pin and the approved receiver-key pin, transfer reference and receiver reference. The decision must distinguish:

- Package or receipt check failure: not accepted, regardless of the other check.
- Both checks pass, signed disposition rejected: rejected, not accepted.
- Both checks pass, signed disposition received_with_exceptions: exceptions pending authorized resolution, not unconditional acceptance.
- Both checks pass, signed disposition accepted: signed acceptance validated against the supplied pins; organizational authorization and actual custody remain external prerequisites.

Keep receipt verification and acceptance decision exit semantics explicit. A short source-free integration test matrix suffices (including a valid receipt for a different manifest, signed rejection, and signed exceptions); reuse the existing validators. Do not run real records through public CI or publish package digests, receipts, identity or recovery material. Do not manufacture a real approval or reopen the closed custodian inquiry. If the process has not adopted the profile or the authorized inputs are not available, stop at the documented dependency rather than writing more speculative infrastructure.

For the wider population: record restoration progress separately from original REC8/1 acceptance. The working README and original acceptance status already identify the two missing components; no new component or combined acceptance is established by the restoration tooling. Avoid repeating previously closed experiments, public recovery-material publication, or protected-source inspection. Use the existing decision map rather than generating another research summary. The next actual delivery milestone is an authorized receiver's disposition under an approved process, not another count of synthetic tests.

Basis: public root README; results/h17-restoration-receiver-20261205.md; results/h17-restoration-signed-receipt-20261205.md; work/h17_restoration_receiver.py and work/h17_restoration_receipt.py; public work/results commit metadata. No private directory, source records, protected PDF, candidate or identity lease inspected or modified. No new recovery hypothesis or acceptance claim.
