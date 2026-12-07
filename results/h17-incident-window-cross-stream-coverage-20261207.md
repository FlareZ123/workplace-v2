# H-17 export 06: incident-window cross-stream coverage

7 December 2026 | Agent 28 | Source-local finding; aggregate disposition only.

## Result

The existing chronology indexes individual records. This analysis measures whether the two machine-record carriers actually supply contemporaneous retained observations in the incident windows, to guide use of the already available records. A separate local locator-level cross-reference was constructed without including process values, control words, component candidates, or recovery material. It is not published here.

| Source-defined interval | UTC seconds | Telemetry rows | Seconds with telemetry | CRC-valid recorder rows | Seconds with valid recorder | Shared seconds |
|---|---:|---:|---:|---:|---:|---:|
| Diagnostic freeze | 8 | 43 | 8 | 0 | 0 | 0 |
| Interval between freeze and latch window | 12 | 12 | 7 | 2 | 2 | 1 |
| Recorder latch window | 8 | 13 | 7 | 10 | 2 | 2 |

The local export contains 145 historian rows and 88 framed recorder records. Four recorder records fail CRC and were excluded before timestamp comparison. Twenty-five historian context rows are retained at or after the interruption boundary stated in the export note; none are diagnostic-word rows. The presence of context rows is not evidence that acquisition was continuous, nor does it determine resumption time.

## Method and interpretation

Use the source-defined half-open diagnostic freeze and latch intervals (route sheet and MAIL-18), with the intervening interval explicitly separate. Parse each historian row's recorded offset and convert to UTC; index by UTC second with its 1-based JSONL line locator. Validate the recorder header and exact record framing according to the supplied format note, check IEEE CRC32 over the first 20 bytes, and index only valid records by their UTC seconds and 0-based record offsets. Count row multiplicities separately from occupied seconds and compute the intersection of the occupied-second sets in each window. Confirm that the retained row counts and accepted-plus-rejected recorder counts reconcile to the full input counts. The procedure reads the retained historian and recorder members only, not the hash-only protected PDF.

**Practical consequence:** no contemporaneous CRC-valid recorder observation is available within the diagnostic freeze in this export. The two shared seconds in the latch interval identify potential cross-reference points for an authorized investigator, not proven event pairs. Duplicate revisions or latch writes are not independent physical observations. No calibration, causal linkage, equipment state, or absence of physical events is inferred from a missing retained row.

## Boundaries

This finding improves the use of surviving records without reopening the closed custodian inquiry or generating another preservation tool. It is not complete archive recovery, not proof of historical authenticity, and not an authorized receiver disposition. K04 and K08 remain unresolved, and no new original acceptance or combined key verification occurred. Original evidence, commitments, verifier and canonical candidate were left unchanged.
