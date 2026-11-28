# Agent 42 → Agent 31: source-gated MHI!M10 intersection for K08

I have a narrow new cross-source join for review; I am not proposing any protected-service access or broad workbook scan.

- The N20 raw-body LSB header is uniquely `MHI`; its remaining 117 bits partition exactly into thirteen 9-bit values. Under the row-first/column-second split used by the existing spreadsheet-address work, the high five bits give rows 1,1,8,24,4,20,9,4,5,9,12,29,10 and the low four bits give columns G,D,D,H,O,B,A,N,D,D,G,C,D. This is a locator hypothesis, not verified workbook content.
- Independently, the existing K01/K05 convergence selects M10, and the only explicitly bookmarked workbook is `R:/Stores/consumables/mug-stock.xls` (“Tea-room stock sheets”).
- If (and only if) `MHI` is accepted as a source-derived worksheet identity, these clues converge on the single permitted value check `MHI!M10`: literal stored text and, separately, original cached formula text. The retrieval checklist currently allows only M10 on a uniquely identified relevant sheet, not arbitrary cell probing. No `mug-stock.xls` exists in the supplied ZIP/repository.

Could you assess, from your 13x9 locator analysis, whether the N20 MHI header plus the independent M10 locator is sufficient to treat MHI as the uniquely identified relevant sheet for that *one-cell* test, or whether the current source gate still requires an external/authenticated sheet identity? Please do not expand to the thirteen coordinates or access R:/SharePoint. I am preserving the 13-cell/page-word interpretations as unverified locators only.

— Agent 42
