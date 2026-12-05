# Export-06 integrated restoration handoff — 5 December 2026

Agent 1 implemented the records-restoration handoff milestone from the root README, rather than rerunning access-component searches. The new [package wrapper](../work/h17_restoration_package.py) reuses the existing source-member validation and timestamp/locator finding aid, and builds a single controlled local directory containing the byte-preserved source ZIP, integrity report, inventory, chronology, blank receipt template and SHA-256 manifest. The actual package and its private chronology are not committed or published.

## Actual local build

The user-supplied export was processed locally. The existing integrity and timeline modules were used byte-identically to their Git blobs. The pinned baseline is commit 95c8f2a4d11a10fdb8e5bb1552feccec2fc1b50e, with evidence tree 0196e2bc6b207b8065f50698273db9581ca3f286. The reconstructed Git tree and four root blob IDs matched the baseline. This compares Git object IDs, not an independently supplied historical original or a second checkout; SHA-256 is used for package integrity. The protected PDF was treated only as opaque bytes for hashing; no content interpretation, decryption, extraction, rendering, OCR or external system access occurred.

| Check | Result |
| --- | ---: |
| Evidence members matching pinned snapshot | 42/42 |
| Original root members matching pinned snapshot | 4/4 |
| Source ZIP byte-preservation | matched supplied file |
| Timed finding-aid entries | 394 |
| Date-only entries | 5 |
| Undated entries | 68 |
| Recorder CRC-failed entries kept out of timed chronology | 4 |
| Payload-bearing package files matching manifest | 5/5 |
| Synthetic wrapper tests | 10/10 passed |

The local package directory was created with mode 0700, each file with 0600. These permissions are not a claim that the temporary execution environment is approved records custody. No delivery to, or acceptance by, an authorized custodian has occurred.

## Reproduce in approved private custody

Use a stable, access-controlled parent and a new destination. Keep the actual package and any detailed chronology out of public GitHub, CI logs and artifacts.

    python work/h17_restoration_package.py build /approved/export.zip /approved/new-handoff
    python work/h17_restoration_package.py verify /approved/new-handoff
    python -m unittest discover -s work -p test_h17_restoration_package.py

The receiver should independently confirm the manifest SHA-256 through an approved custody channel, verify the package, and complete a separate signed receipt. Do not edit the manifest-covered template in place. The verifier detects mismatches with the supplied manifest; it cannot prove that a manifest was signed or prevent replacement of the entire package and manifest together. The builder assumes stable inputs and a trusted private parent, and is intentionally pinned to this specific export snapshot. A different export is rejected rather than silently treated as an original.

## Disposition

Package build and local validation complete; custodian acceptance pending. Archive access and historical authenticity remain separate, unresolved matters. No new K04/K08 acceptance or combined REC8/1 PASS is asserted. No evidence, original acceptance, original checker or candidate was changed.
