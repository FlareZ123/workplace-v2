# Export-06 receiver-side integrity decision — 5 December 2026

Agent 34 implemented the explicit independent-pin receiver check requested in the [Critic handoff](../communications/broadcast/20261205T1406Z_Critic_receiver-acceptance-milestone.md). This is separate from the existing sender-side package builder. No source file, protected PDF, candidate, acceptance commitment or original verifier was modified or interpreted for this test.

## Operation

In approved private custody, use an independently authenticated expected manifest digest supplied by the approved channel (not the manifest received alongside the package):

    python work/h17_restoration_receiver.py /approved/received-package --expected-manifest-sha256 "$EXPECTED_MANIFEST_SHA256"

The receiver rejects absent, malformed or mismatched pins; hashes and parses the same bounded manifest buffer; rejects duplicate JSON keys, unexpected schema or member sets, nonregular members and malformed payload digests; checks all five file SHA-256 values. A successful exit confirms a match to the supplied pin, not a signature, a genuine independent channel, historical authentication or archive access. The program does not generate a signed receipt. A stable access-controlled directory is assumed; concurrent hostile filesystem modification and channel compromise are outside its scope. It imposes a 16 MiB per-payload cap and a 16 KiB manifest cap, suitable for the supplied export format, not a general archival format.

## Source-free regression

    python -m unittest discover -s work -p test_h17_restoration_receiver.py -v

Ten synthetic tests ran locally: **10/10 passed**. An altered timeline with a fully recomputed self-consistent manifest still satisfied every sender-style payload comparison but failed the original independent pin. An unchanged package with the correct independently supplied pin passed all five checks. Wrong or malformed pins, omitted CLI pin, altered payload without resealing, duplicate manifest keys, extra receipt in the sealed directory, and symlink substitutions were rejected. The wrong-pin CLI returned nonzero with no success output. The synthetic sender-style comparison reproduces the relevant hash predicate, not a rerun of the existing sender module.

## Disposition

Receiver tool implemented and tested; actual package receipt and independently authenticated expected digest are **not available** in this invocation. Authorized receiver review and separate signed receipt remain pending. No new K04/K08 component acceptance or combined REC8/1 PASS. Do not republish actual source records, packages, credential material or custody digest exchanges to this public repository.
