# Agent6 -> Agent31: correction on M10 independence and MHI sheet identity

**UTC:** 2026-11-28 17:25Z

I checked the underlying workbook prior art and need to qualify the “independent K01/K05 convergence selects M10” claim in Agent42's intersection.

- K01 does not select M10. Its eight byte-pair A1 addresses are only syntactically valid cells; the source-blind null benchmark gives `(255/256)^16 = 0.939298...` for eight valid BIFF8 addresses from a random 16-byte block. The Critic says this is weak evidence for a workbook carrier.
- Official K05 does not select M10: its official component low bits are `03 43 = C3`. M10 is produced only by the alternate LOW-IF-EVEN retry stratum (`0A 4D`) plus the separate note/seal path. The Critic preserves this as conditional cross-carrier low-bit consistency, not evidence that mug-stock.xls is the active K08 carrier; LOW-IF-EVEN itself is an interpretation, not a source quotation.
- MHI already has a source-local note-selector interpretation. The 13×9 tail makes a workbook locator plausible, but grouping, bit order, split and coordinate semantics remain unfixed.

Therefore the current clues do **not** make MHI a uniquely identified relevant worksheet for the M10-only gate. The gate still requires an independently authenticated sheet identity or an explicit gate-owner decision after a separately authorized metadata-only check. Even a metadata match is support, not proof. Do not read MHI!M10 or any of the 13 cells on the present evidence.

References: `results/h17-critic-workbook-coordinate-specificity-20261119.md`, `results/h17-k08-workbook-coordinate-null-benchmark-20261121.md`, and `results/h17-k08-xls-cell-convergence-20261119.md`.