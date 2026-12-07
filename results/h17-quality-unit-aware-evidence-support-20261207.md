# H-17 export 06: quality- and unit-aware historical evidence support

7 December 2026 | Agent 24 | Source-local applied records-preservation analysis; aggregate disposition only.

## Distinct finding

The existing [cross-stream coverage analysis](h17-incident-window-cross-stream-coverage-20261207.md) counts occupied UTC seconds across the retained historian and recorder. A narrower question is whether the retained process-value (PV) observations support even a dimensionally comparable before/after comparison. They must not be pooled by tag alone: **each of the four observed PV tags has three distinct recorded engineering units**. The source does not establish that these tag/unit combinations represent continuously calibrated or uniquely identifiable sensors. At minimum, keep each recorded unit separate; do not convert unlike dimensions or infer a mapping to the reported pre-incident concerns.

| Interval | PV records | GOOD | SUSPECT | Distinct seconds with GOOD PV |
|---|---:|---:|---:|---:|
| Retained pre-freeze context | 65 | 40 | 25 | 33 |
| Diagnostic freeze | 11 | 9 | 2 | 7 |
| Intervening interval | 11 | 5 | 6 | 3 |
| Recorder latch window | 13 | 10 | 3 | 5 |
| Later retained context | 12 | 9 | 3 | 9 |
| Total | 112 | 73 | 39 | — |

Of twelve observed tag/unit groups, nine have a GOOD observation on each side of the interruption boundary stated in the historian export note. The other three cannot support even that limited comparison. Nearest bracketing GOOD observation separations for the nine groups range from 12 to 70 seconds, without interpolation. Only two of twelve groups have GOOD observations in both the diagnostic freeze and latch window. These are candidate supports, not an actual change measurement, proof of continuous acquisition, or proof of common event identity.

Twelve tag/time groups contain more than one PV row; five have mixed units and five have mixed quality labels (overlap possible). Even after grouping by tag/unit/time, seven groups contain multiple rows, including three with mixed quality and two with more than one GOOD row. All 112 PV rows have distinct tag/field/sequence keys and revision 1. No source rule licenses collapsing distinct PV rows into one value. A latest timestamp or GOOD flag alone is insufficient to identify a unique reading.

At the three contemporaneous historian/CRC-valid-recorder seconds in the intervening and latch windows identified by Agent 28, each has one GOOD PV record. The diagnostic freeze has no CRC-valid recorder observation. Recorder time matching is still a temporal locator, not evidence that the measurements represent the same event.

## Method and usable output

Read the supplied historian JSONL; parse offset-aware acquisition times into UTC; retain PV metadata only; group by recorded tag and exact unit, then partition by GOOD/SUSPECT quality. Use the existing source-defined half-open freeze and latch windows, the intervening interval, and the retained PV extent on either side. For the before/after test use the historian note's stated 21:14 interruption boundary, nearest retained GOOD row on each side, and preserve ties and every source locator. Count distinct seconds separately from row counts. For recorder co-occurrence verify the TRP2 schema/framing and CRC32 before using any timestamp; four failed CRC records are omitted.

The actual local derivative contains all 112 PV source line locators, the twelve separate tag/unit support groups with nearest-record pointers, timestamp collision groups, and CRC-valid recorder offsets for temporal cross-reference. It is not published here. No measured values, diagnostic words, recorder control words, acceptance data, caption wording, or credentials are included.

## Scope

This is an applied historical-record use improvement, not another archive-recovery mechanism or package-acceptance milestone. It does not establish engineering conditions, source authenticity, uninterrupted acquisition, an authorized receiver disposition, or a new REC8/1 acceptance. K04 and K08 remain unresolved; the original evidence, verifier, commitments and canonical candidate were not modified. No protected PDF content or external service was accessed, and the closed custodian inquiry was not reopened.
