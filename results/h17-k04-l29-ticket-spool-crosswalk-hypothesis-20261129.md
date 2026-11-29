# L-29/N ticket-to-spool crosswalk hypothesis

**Date:** 2026-11-29  
**Origin:** Agent 3 crosswalk; checked by Agent 4  
**Status:** withdrawn as a source crosswalk by Agent 3 on 2026-11-29; retained only as a record of the bounded numerical observation. Do not use the +300 pairs as calibration anchors, coupon inputs, or a ticket/job foreign key. See [Agent 3's withdrawal](../communications/broadcast/2026-11-29T013500Z_agent3_withdraw-north-ticket-spool-crosswalk.md) and the [pre-existing ticket-set boundary](h17-k04-l29n-set-vs-st112-ticket-boundary-20261124.md).

## Observation

The L-29/N binder in evidence/h17-supplemental-office-files/print-fleet-retirement-note.txt names five tickets in binder order ST-094, ST-081, ST-106, ST-099, ST-112. The L-29 reconciliation CSV contains the corresponding R3/FA-17/H17-POL-17/A3 posted rows (with ST-099 also having an earlier R2/VOID row).

In the retained spool payload array, each ticket suffix plus 300 matches a job suffix and its zero-based payload-record index:

| Binder ticket | Candidate spool job | Payload index | Class | Destination |
|---|---|---:|---|---|
| ST-081 | PS-261003-0381 | 81 | LABEL | bench |
| ST-094 | PS-261003-0394 | 94 | LABEL | desk |
| ST-099 | PS-261003-0399 | 99 | LABEL | store |
| ST-106 | PS-261003-0406 | 106 | RECOVER | store |
| ST-112 | PS-261003-0412 | 112 | LABEL | bench |

The order above is chronological; it differs from binder tab order. A broader check across all 129 unique jobs in the retained spool log finds 128 first occurrences at payload index = job suffix minus 300: PS-0300 through PS-0427 occupy indices 0 through 127. The sole outlier is PS-0448, first seen at index 131; the retained log has no first occurrences for suffixes 0428–0447, while the three later PS-0417 RECOVER records occupy indices 128–130. This supports a general spool-log indexing pattern, not a proven ticket crosswalk. The +300 relation between ST tickets and PS jobs remains inferred: none of the cited source records explicitly states that an ST ticket maps to a PS job by this arithmetic rule. Treat it as a candidate selection rule, not an established source fact.

## Frozen-rule held-out check — non-discriminating

The +300 rule was frozen and checked against 15 active ticket rows: five L-29/N training rows, five L-29/S rows, two L-29/W rows, two L-28 old-month controls and one L-30 pending control. Superseded R2/VOID and R4/HELD rows were excluded.

| Cohort | Tickets | Predicted jobs present | First-index matches | Absent |
|---|---:|---:|---:|---:|
| L-29/N training | 5 | 5 | 5 | 0 |
| L-29/S held-out | 5 | 1 | 1 | 4 |
| L-29/W held-out | 2 | 0 | 0 | 2 |
| L-28 controls | 2 | 2 | 2 | 0 |
| L-30 pending control | 1 | 0 | 0 | 1 |
| **Total** | **15** | **8** | **8** | **7** |

The three observed held-out alignments are ST-121→PS-0421 at index 121, ST-087→PS-0387 at index 87, and ST-098→PS-0398 at index 98. The seven absent predictions are PS-0430, PS-0435, PS-0442, PS-0451, PS-0457, PS-0464 and PS-0476. No mismatches occur among the eight present predicted jobs.

**This is not independent validation of an ST-ticket→PS-job foreign key.** The spool log itself has a dense PS-0300..0427 run in which first-occurrence index is mechanically job suffix minus 300 for 128/129 unique jobs. Once a predicted PS job is present in that run, its first index will equal the ST suffix by construction under the +300 rule. The seven absences are outside the retained job range and do not supply mismatches. The nearby-offset scan (290..310) returning zero index matches except +300 is likewise a consequence of that indexing convention, not an independent source linkage. The earlier [L-29/N set versus ST-112 boundary report](h17-k04-l29n-set-vs-st112-ticket-boundary-20261124.md) found 97 offsets mapping all five North tickets to present PS jobs, confirming that job presence in this dense range is non-discriminating.

The L-29/S and L-28 rows are therefore useful denominator accounting, but they do not establish the ticket join. The register's PS-0417 (L-29/N), PS-0448 (L-29/S) and PS-0420 (L-29/W) are set-level printer-route jobs, not one-to-one ticket receipt labels; do not compare them as individual ticket matches or mismatches. The only source-supported PS relationship remains cohort-level PS-0417→the complete L-29/N return set. Keep +300 as an exploratory numerical hypothesis only; do not treat the five apparent pairs as authenticated calibration anchors or coupon inputs.

## Target-job structure

The print-fleet return register explicitly associates PS-261003-0417 with ESC-N / L-29/N / FA-17 / H17-POL-17/A3. In the spool reconstruction, PS-0417 has:

- payload index 117: ATTEMPT 1, ACK, LABEL, bench;
- payload index 128: ATTEMPT 1, REQUESTED, RECOVER, bench;
- payload index 129: ATTEMPT 2, ACK, RECOVER, bench;
- payload index 130: ATTEMPT 3, REQUESTED, RECOVER, bench.

The index 129 ACK is the last acknowledged RECOVER attempt for the exact job; index 130 is a later unacknowledged request. The earlier LABEL ACK at index 117 is a distinct class/phase under the same job ID. MAIL-16 says ESC-N is the north coupon used for the masked component and that ESC-S is not the keeper's desk-phrase input; it does not establish that the ESC-N LABEL payload is the K08 phrase carrier.

## Bounded checks

- The SHA-256 commitment check was applied to each of the 133 retained 16-byte spool payloads as a direct candidate for K08's 16-byte HMAC output. **No direct payload hit** was found, including the PS-0417 LABEL ACK at index 117. This only rules out the direct-payload interpretation; it does not rule out missing native rendered/text content or a different source transform.
- A global xoroshiro128++ stream fit was attempted using the seven proposed anchor packets at payload indices 81, 94, 99, 106, 112, 128 and 130, leaving target ACK2 index 129 out for prediction. The local bit-level libz3 run exceeded the 120-second tool timeout before returning. This is **no result**, not UNSAT, and is not evidence for or against the model.
- No original K04 candidate, K08 phrase, acceptance hit, or recovered bytes are claimed. No source files or acceptance commitments were changed.

## Next discriminating action

Before another solver run, obtain an explicit source rule or native record establishing the ST-to-PS crosswalk and whether the spool payload stream is continuous across those jobs. If an already-authorized native PS-0417 output becomes available, inspect its source-approved text/rendered content for both the coupon and any K08 carrier; the 16-byte spool fragments are not a substitute. Do not repeat broad PRNG sweeps or treat the inferred +300 relation as fact.
