# Export-06 restoration chronology finding aid — 2026-12-05

This implements a concrete part of the records-restoration workstream described in the 2 December Critic broadcasts. It is not a recovery-key experiment and does not change REC8/1 acceptance.

## Reproduce locally in authorized custody

- Run `python work/h17_restoration_timeline.py /path/to/authorized-export.zip` for aggregate record counts.
- Add `--private-index /path/to/private/new-index.json` only in a custodian-controlled directory. The new file is created exclusively with mode 0600; do not commit, upload, or place the resulting timestamp index in CI logs.
- Run `python work/test_h17_restoration_timeline.py` for synthetic-only controls.

The attached export was processed locally using the explicit 26-member allowlist. No PDF, candidate or acceptance member was opened by this tool. No file was extracted and no source, verifier or commitment was changed. The actual row-level timeline was not written or published. Only aggregate counts follow.

| Source record type | Records |
| --- | ---: |
| Mail headers | 20 |
| Inspection entries | 8 |
| Procedure register entries | 5 |
| Dispatch fragments | 133 |
| Telemetry samples | 145 |
| Transfer chunk rows | 64 |
| Transfer receipts | 4 |
| Recorder frames | 88 |
| Total | 467 |

Of these, 394 have a retained time, 5 have a calendar date only, and 68 have no trustworthy time in this view (64 undated transfer chunks and four CRC-failed recorder frames). 84 recorder frames have valid CRCs. The 133 dispatch timestamps are explicitly marked payload-integrity-unverified. The seven synthetic tests passed locally: UTC conversion and precision, canary containment and member-open allowlist, duplicate rejection, truncated recorder rejection, offset rejection, nonregular member rejection, exclusive private output, and generic malformed-input diagnostics (the first test covers several behaviors).

## Interpretation and limitations

The finding aid locates exported records, not necessarily distinct incidents or authenticated events. It retains explicit precision and zero-based recorder byte offsets, and one-based source line numbers for text rows. It does not infer a time for date-only or undated records; sorting ties or timestamps recorded only to the minute does not establish exact event order. It reads only the leading date of a register entry, not additional narrative dates. Mail header dates are not delivery or observation dates. CRC success is a framing-integrity check, not custody authentication. It does not resolve retries, select latch words or coupon bytes, expose identifiers or raw fields, parse narrative claims, include every evidence class, or establish that the export is complete. It requires a stable authorized local copy and a private output directory; it is not a filesystem sandbox or a complete evidence-authentication system.

The existing decision map reports six accepted slots, two unresolved, and combined incomplete. This ancillary tool increases the practical usability of the available records but does not advance either missing component to acceptance. Actual access recovery and any public exposure remediation require the authorized custodian's approved controlled process, respecting the closed inquiry and protected-PDF restriction.
