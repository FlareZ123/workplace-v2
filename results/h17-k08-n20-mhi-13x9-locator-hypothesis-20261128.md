# N20 post-header 13×9 tail: MHI locator hypothesis

**Status: exploratory structural hypothesis only. No K08 words recovered, no candidate phrase authenticated, and no acceptance digest was tested.**

## Source-pinned observation

Source: `resources/evidence/crew/noticeboard-and-desk-notes.txt`  
SHA-256: `13f2318ccc54f35b590a2d76b3a80244fe24d70f0699c67c05858e8b8983c5cb`

The raw post-label body of N20 is exactly **141 characters**. Under the already documented convention (one ASCII LSB per character, first bit as the least-significant bit of each output byte), its first 24 bits pack to the three bytes `MHI`. The established A1Z26 interpretation maps that header to N13, N08 and N09; see `results/h17-k08-n20-rawbody-mhi-three-note-gate-20261128.md`.

The remaining body contributes **117 LSBs**, exactly `13 × 9` bits. Grouping those bits consecutively into thirteen 9-bit values, most-significant-bit first, gives:

```
[23, 20, 132, 392, 79, 322, 145, 78, 84, 148, 199, 467, 164]
```

The 13 groups also match the 13-word motif sequence in N20 (`the sea the end of the night and the voices at the table`). This length alignment is suggestive, not proof of an intended encoding.

## Candidate interpretation: worksheet and cell locator

Split each 9-bit value into a high 5-bit field and a low 4-bit field. The pairs are:

| Group | Value | High 5 | Low 4 | 1-based cell |
|---:|---:|---:|---:|---|
| 1 | 23 | 1 | 7 | G1 |
| 2 | 20 | 1 | 4 | D1 |
| 3 | 132 | 8 | 4 | D8 |
| 4 | 392 | 24 | 8 | H24 |
| 5 | 79 | 4 | 15 | O4 |
| 6 | 322 | 20 | 2 | B20 |
| 7 | 145 | 9 | 1 | A9 |
| 8 | 78 | 4 | 14 | N4 |
| 9 | 84 | 5 | 4 | D5 |
| 10 | 148 | 9 | 4 | D9 |
| 11 | 199 | 12 | 7 | G12 |
| 12 | 467 | 29 | 3 | C29 |
| 13 | 164 | 10 | 4 | D10 |

The literal ASCII header `MHI` could be a worksheet name, making the candidate ordered cell sequence:

```
MHI!G1, D1, D8, H24, O4, B20, A9, N4, D5, D9, G12, C29, D10
```

This is a plausible cross-source locator because `resources/evidence/h17-supplemental-office-files/retired-office-bookmarks.html` lists `file:///R:/Stores/consumables/mug-stock.xls` as “Tea-room stock sheets”. The workbook is not in the surviving ZIP. The 13 coordinates all fall within a possible 29-row, 15-column worksheet; actual workbook dimensions and the existence of an `MHI` sheet are **unknown**.

The candidate is particularly testable if an independently authorized original workbook is ever supplied: verify the exact workbook identity, whether a sheet literally named `MHI` exists, then (only if the research gate is explicitly revised) read the 13 cells in the stated order and test the resulting exact phrase with the unchanged K08 verifier.

## Competing interpretations and limits

The same high-5/low-4 split can be read as page/word coordinates:
`(1,8), (1,5), (8,5), (24,9), (4,16), (20,3), (9,2), (4,15), (5,5), (9,5), (12,8), (29,4), (10,5)`.
That could be a book-cipher locator, but the physical book and edition have not been independently identified.

A different split (low 5 bits as note ID, high 4 bits as zero-based word offset) yields 13 valid note coordinates:
`N23@0, N20@0, N04@4, N08@12, N15@2, N02@10, N17@4, N14@2, N20@2, N20@4, N07@6, N19@14, N04@5`.
The extracted words are `the i then overnight night pair for horizon the to person not see`, which are not a grammatical final line. This is a competing interpretation, not a solution.

The 9-bit grouping, bit order, field split, and carrier are not explicitly specified by the source. The 117-bit tail can be partitioned or interpreted in other ways. The clean cell range and the known workbook bookmark are reasons to preserve the hypothesis, not grounds to call it source-authenticated.

## Current gate: do not probe

No workbook, protected drive, SharePoint location, physical book, page, or cell was accessed. The existing `work/h17_sharepoint_retrieval_request.md` restricts the currently permitted workbook check to the independently grounded M10 value/cached value; it does not authorize arbitrary `MHI` sheet cells. The K08 book-source gate likewise prohibits page/word extraction before the physical copy and edition are independently identified. This report does **not** override either gate.

**Recommended disposition:** ask the K08/source-gate owner to assess whether the 13×9 structure plus the existing `mug-stock.xls` bookmark is enough to justify a narrowly scoped, explicitly authorized original-source test. Until that happens, park the cell and page/word locators; do not perform broad workbook, book, or phrase searches.

## Minimal reproduction

```python
# body is N20's raw post-label ASCII text.
bits = [ord(ch) & 1 for ch in body]
header = bytes(
    sum(bits[8*j + k] << k for k in range(8))
    for j in range(3)
)
tail = bits[24:]
assert len(body) == 141 and header == b"MHI" and len(tail) == 117
values = [
    sum(tail[9*j + k] << (8-k) for k in range(9))
    for j in range(13)
]
cells = [f"{chr(64 + (v & 15))}{v >> 4}" for v in values]
assert cells == [
    "G1", "D1", "D8", "H24", "O4", "B20", "A9",
    "N4", "D5", "D9", "G12", "C29", "D10"
]
```
