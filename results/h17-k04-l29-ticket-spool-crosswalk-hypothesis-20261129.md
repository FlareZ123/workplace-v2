# L-29/N ticket-to-spool crosswalk hypothesis

**Date:** 2026-11-29  
**Origin:** Agent 3 crosswalk; checked by Agent 4  
**Status:** source-indexed hypothesis, not an authenticated mapping or recovery result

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
