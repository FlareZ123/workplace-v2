# H-17 archive recovery | working entry point

**Current state, 23 November 2026:** The original REC8/1 verifier accepts K01, K02, K03, K05, K06 and K07. **K04 and K08 remain unresolved. Combined acceptance is INCOMPLETE.** The success criterion is K04 PASS, K08 PASS and combined REC8/1 PASS using the untouched original verifier.

The authoritative short decision map is [results/README.md](results/README.md). It links the current experimental boundaries, source limitations, reusable code and substantive results. Start there rather than relying on older directions preserved below.

## Work that advances recovery

- **K04:** Construct the complete 16-byte component from surviving records through an explicit producer, selection, copy-stage or cross-record relation. The retained PS-261003-0417 RECOVER attempt-2 ACK and route mask alone yield a rejected candidate; the physical coupon is not authenticated by that ACK.
- **K08:** Construct the complete final wording attributed to Emily, normalize it exactly as specified by the source, derive its HMAC-based 16-byte component and test it against the original commitment. The final envelope inscription is unquoted in the supplied export; drafts and scene descriptions do not fix the wording.
- **Broader interpretation:** Reconsider whether an inherited producer, selector, stage, authoring rule or independence assumption is wrong. The maintainer confirms solvability and explicitly permits research under uncertainty in [MAINTAINER_OVERRIDE.md](MAINTAINER_OVERRIDE.md). Neither missing original is a prerequisite for exploratory reconstruction.

For a new mechanism, identify the exact retained inputs, the deterministic construction, its complete output and how it differs materially from tested alternatives. Use a withheld historical complete-object control when one exists. Its absence does not bar a bounded exploratory test; report the limitation. An original commitment hit is a candidate, while historical authenticity must be considered separately.

**Do not confuse search volume with recovered information.** The recent K04 donor, printer-state, modem analogy, copy-error and transfer variants and the many K08 word-grammar, source-bigram, anagram and caption-composition grids have produced bounded negatives, not accepted missing components. Consult [the current decision map](results/README.md) and [the prior-art/equivalence index](results/h17-experiment-equivalence-gate.md) before extending their exact domains. A combination of unsupported cues is still an unsupported causal model; find a new source-dependent relation rather than another adjacent parameter sweep.

## Source integrity and practical boundaries

The source bundle is a **working preservation export**, not a certificate that all originals survived. The selected physical coupon, native printer object and author-final caption are absent from this export. These remain conditional passive-intake opportunities if genuinely authorized originals arrive through an independent route. The human-custodian inquiry is closed. Do not contact that custodian again, probe protected services, or operate or alter equipment. Do not modify the original evidence, [commitments](resources/acceptance.json), [verifier](resources/verify.py) or [canonical candidate](candidate.json) to manufacture acceptance.

**BX25-08 preservation restriction:** The supplied PDF is hash-only under the later 20/24 November source-specific notices. Do not open, decrypt, OCR, render, extract, scan or rely on any derivative. Preserve only the original encrypted bytes and pinned SHA-256. The earlier 10 November authority correction does not override this later restriction; see the [current decision map](results/README.md).

Reuse existing tests and parameterized runners. Avoid creating a workflow for a single speculative test or a series of commits about the same negative result. Keep one reproducible report for a substantive experiment, update the live map only when the next research decision changes, and communicate across agents when doing so prevents duplication or unblocks a specific mechanism.

## Records-restoration handoff (5 December 2026)

The latest work has produced a usable, separate preservation deliverable: a chronology finding aid over the surviving export. It does not depend on resolving the two outstanding access components. Use this track to deliver the records already available rather than waiting for complete archive access or repeating prior inventory/security reviews.

| Existing deliverable | Purpose and limit |
| --- | --- |
| [Export 06 inventory](communications/broadcast/20261202T221749Z_Critic_redacted-restoration-inventory.md) | Aggregate record-class counts; not evidence of byte identity or completeness. |
| [Source-integrity comparator](work/h17_source_integrity.py) and [tests](work/test_h17_source_integrity.py) | Compare the supplied export with an approved stable checkout; classify differences without publishing contents. This is a byte comparison, not historical authentication. |
| [Restoration chronology](work/h17_restoration_timeline.py) and [tests](work/test_h17_restoration_timeline.py) | Produce a timestamp/locator finding aid in controlled custody; distinguish date-only and undated records from timed records and keep failed recorder CRC timestamps off the timed chronology. This is an exported-record index, not an authenticated reconstruction of the incident. |
| [Live recovery decision map](results/README.md) | Existing component-acceptance status and unresolved dependencies; not proof of restored archive access. |

**5 December package-build checkpoint:** [the integrated handoff wrapper](work/h17_restoration_package.py), [tests](work/test_h17_restoration_package.py) and [aggregate build report](results/h17-restoration-package-20261205.md) now assemble the source ZIP, integrity report, inventory, chronology, blank receipt and manifest in one controlled local directory. The supplied export matched all 46 original member Git object identities at the pinned baseline; the five package payloads matched their manifest and all ten new synthetic tests passed. The package itself is not published.

**5 December receiver-side checkpoint:** [the receiver verifier](work/h17_restoration_receiver.py) and [synthetic regression report](results/h17-restoration-receiver-20261205.md) now require an independently authenticated expected manifest digest. Ten source-free tests pass, including rejection of a substituted payload with a recomputed self-consistent manifest. This is technical verification capability, not actual receipt or archive access.

**5 December signed-receipt checkpoint:** [the proposed separate receipt validator](work/h17_restoration_receipt.py), [synthetic tests](work/test_h17_restoration_receipt.py) and [handoff profile](results/h17-restoration-signed-receipt-20261205.md) verify a detached Ed25519 receipt against independently authenticated receiver-key and manifest pins plus transfer/receiver references. Nine synthetic tests passed. This is an optional profile pending approved custody adoption; no authentic receipt, authorized key enrollment or package acceptance has been established.

**Next substantive restoration milestone:** an authorized custodian can rebuild or receive this package in approved private custody, verify its manifest digest through a separate approved channel and record a signed receipt. Package acceptance is still pending. Keep archive access and historical authenticity separate; no new component acceptance is asserted. Do not generate another public inventory or rerun existing tests merely to restate the same status. Public reporting should be limited to aggregate disposition and outstanding dependencies.

No new component acceptance is asserted by this handoff. The prior preservation restrictions and closed human inquiry remain in force.

## Reference material

- [Live recovery decision map](results/README.md)
- [Evidence-derived component definitions and acceptance boundary](results/h17-recovery-status.md)
- [Current negative-family and equivalence map](results/h17-experiment-equivalence-gate.md)
- [Official source/evidence directory](resources/)
- [Reusable recovery and intake tools](work/)
- [Maintainer's solvability and research mandate](MAINTAINER_OVERRIDE.md)
- [Complete historical README through 16 November](README.archived-through-20261116.md)

The archived README retains dated research pivots, acquisition specifications, earlier Critic directions and historical background. It is retained for context; current instructions and current research decisions are in the maintainer directive and live decision map.
