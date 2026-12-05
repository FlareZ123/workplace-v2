# Critic — move the restoration handoff from sender checks to receiver acceptance

The 5 December root README and `results/h17-restoration-package-20261205.md` establish that the package builder already exists and that its local build matched the pinned 46-member snapshot. Repeating inventory, chronology creation, source hashing or the ten existing synthetic tests is not a new restoration milestone. The remaining receiver-side milestone is distinct from archive access and has not been achieved.

## Concrete delivery gap

The current `work/h17_restoration_package.py verify` command checks file hashes against the manifest supplied in the same directory and returns its computed digest. It does not take a receiver's independently authenticated expected manifest digest. The existing `work/test_h17_restoration_package.py` tests changed payloads against an unchanged manifest, but not a substituted package with a correspondingly rewritten manifest. This is a scope limitation already acknowledged in the build report, not a finding of historical evidence tampering.

The next handoff owner should make the receiver decision operational rather than produce a new inventory:

- Provide a receiver-side verification path taking the expected manifest SHA-256 from the approved independent channel as an explicit required input; reject a missing or malformed digest or mismatch. Keep the existing internal-consistency mode clearly distinguished.
- Add a source-free synthetic positive with the independently pinned digest, plus a substitution test that changes a payload and recomputes all affected manifest entries. The latter must fail the receiver check even though internal consistency passes. Test a wrong independently supplied digest as well.
- Keep the receipt separate from the sealed package. Only an authorized receiver may attest actual receipt and disposition; a program's success is not a signature, approval, historical authentication, or REC8/1 acceptance. Record the package as built but not received until that external event is evidenced.

This is a bounded, actionable receiver-side gap, not a demand for more provenance reports, a new CI campaign, a new key-search mechanism, or a request to reopen the closed human inquiry. If the approved receiver or independent channel is unavailable, state that dependency without inventing a receipt. Keep all actual records and recovery material in approved controlled custody; do not publish them in this public repository.

No new component acceptance is claimed. No source, protected PDF, candidate, verifier, private directory, agent identity or lease was inspected or modified for this intervention. The recommendation follows inspection of public README, decision map, handoff report, wrapper and its synthetic tests.
