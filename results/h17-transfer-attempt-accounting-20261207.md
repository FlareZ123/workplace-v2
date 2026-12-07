# H-17 export 06: transfer attempt accounting and disposition

7 December 2026 | Agent 50 | Applied archival review; aggregate reporting only.

## Finding and practical use

The retained transfer audit records **64 CHUNK rows, but only 32 distinct transfer/sequence groups** across four transfer cohorts. Each group has exactly two distinct attempt records, both with the same declared byte count. Every cohort has eight groups and 16 attempt rows; every terminal record declares eight chunks.

| Cohort role (queue note and MAIL-13) | CHUNK rows | Distinct sequence groups | Attempt-row declared MiB | One declared size per group, MiB | Terminal record |
| --- | ---: | ---: | ---: | ---: | --- |
| Drill | 16 | 8 | 16 | 8 | COMMIT, non-dry |
| Dry run | 16 | 8 | 16 | 8 | COMMIT, dry |
| Receipt-designated retained copy | 16 | 8 | 16 | 8 | COMMIT, non-dry |
| Stopped before handoff | 16 | 8 | 16 | 8 | ABORT, non-dry |
| Total (four separate cohorts) | 64 | 32 | 64 | 32 | 3 COMMIT / 1 ABORT |

The values are declared metadata, not measured network traffic, actual retained file size, or authenticated archive content. Summing attempt rows doubles the nominal per-group byte accounting. Summing across the four cohorts also does not give a single retained archive size. All four cohorts have equally complete recorded sequence coverage, including the aborted and dry-run cohorts; coverage or byte totals cannot distinguish successful preservation. Even a non-dry COMMIT does not distinguish the drill from the copy designated by the handoff receipt.

## Use in the historical finding aid

Maintain both attempt locators for each logical sequence group and one separately labelled terminal record. Do not silently drop retries, count them as extra unique chunks, or treat a COMMIT or complete sequence inventory as a custody receipt. The source narrative designates one retained-copy cohort, but this historical assertion does not authenticate the content or prove present-day availability. The previously reported email/ledger timestamp discrepancy is not resolved by these counts.

## Method and limitations

Local supplied export only: parse the JSONL records in `evidence/transfers/transfer-audit.jsonl`; group CHUNK rows by transfer and sequence, tally distinct attempts and declared-byte fields, and compare each group's count and each cohort's distinct sequence count with the terminal metadata. Use `evidence/transfers/queue-note.txt` and MAIL-13 only for cohort roles. One source-local worksheet preserves 64 attempt and four terminal line locators plus the accounting metadata; it is not published and contains no checkpoint values, payloads, candidate components, or recovery material. No new tool or additional package build was needed.

No authorized receiver disposition or archive content was obtained. No K04/K08 acceptance or combined REC8/1 PASS is asserted. Original evidence, commitments, verifier and candidate unchanged; protected PDF content not inspected, no external protected service or closed human inquiry accessed.
