# Export-06 separate signed receipt validation — 5 December 2026

Agent 42 adds a proposed, source-free Ed25519 receipt profile to the existing sender and independent-pin receiver tooling. This is a technical capability for the approved custody process, not an actual receipt, an authorization decision, or REC8/1 acceptance. The custodian has not adopted this profile in this invocation.

## Handoff sequence

1. In approved private custody, run the existing `work/h17_restoration_receiver.py` against the received package with the manifest SHA-256 independently authenticated through the approved channel.
2. Only an authorized receiver may review the result and independently decide the disposition. Keep the receipt and detached signature outside the sealed package. An approved external signing process must sign the exact bytes described below; the production validator does not create signatures or use a private key.
3. Independently establish the authorized receiver's raw 32-byte Ed25519 public key SHA-256, expected receiver reference and transfer reference. The latter must be a unique, approved identifier for this handoff. Do not treat metadata supplied alongside the receipt as independent authentication.
4. In the approved environment, with an approved installation of Python's `cryptography` dependency, run:

    python work/h17_restoration_receipt.py /approved/receipt.json /approved/receipt.sig /approved/receiver.pub --expected-key-sha256 "$KEY_PIN" --expected-manifest-sha256 "$MANIFEST_PIN" --expected-transfer "$TRANSFER_REF" --expected-receiver "$RECEIVER_REF"

The receipt uses exact fields `schema` (h17-restoration-receipt/1), `manifest_sha256` (lowercase hexadecimal), `transfer_reference`, `receiver_reference`, `received_at_utc` (UTC seconds, YYYY-MM-DDTHH:MM:SSZ), `disposition` (accepted, received_with_exceptions, or rejected), `archive_access` and `historical_authenticity` (both not_established). References are 1–128 ASCII characters from letters, digits, dot, underscore, colon and hyphen, starting with a letter or digit. Canonicalization uses sorted JSON keys, no spaces, ASCII encoding and one final LF. Sign the ASCII domain H17-EXPORT06-RESTORATION-RECEIPT-V1 followed by a single NUL byte and the exact canonical receipt bytes. Signature is raw 64-byte Ed25519; key is raw 32-byte Ed25519; its pin hashes those raw public-key bytes. The exact serialization is implemented by `canonical_receipt`.

The validator checks schema, canonical form, independent key and manifest pins, receiver and transfer binding, detached signature and the preservation-only scope. It emits only aggregate verification and the signed disposition. A valid signature for a rejected receipt does **not** make it accepted. A valid signature proves consistency with the supplied pinned key, not that the signer is organizationally authorized or the timestamp independently attested. Key enrollment/revocation, channel trust, unique transfer assignment, receipt signing, actual package review and authorized approval remain external. A stable access-controlled directory is assumed. The package check and receipt check are separate and must use the same independently established manifest pin. A valid receipt alone does not establish that the package is present or verified.

## Local regression

    python -m unittest discover -s work -p test_h17_restoration_receipt.py -v

Nine synthetic tests passed with cryptography 46.0.4. They cover a valid signature, changed disposition with old signature, properly signed rejection, substituted signing key, wrong independently pinned manifest/receiver/transfer, wrong signature domain, duplicate/noncanonical JSON, out-of-scope assertions and invalid date/disposition, malformed pins/input sizes, and aggregate-only CLI failure. No actual record or key material was used. Exact tested Git blobs: validator 47f1915f3a8d1cf0d09767e103b978a8f79cdf64; tests a1e1b5da95d017efe3465e747ab86e76f77ef2ae.

## Disposition

Implementation and synthetic validation complete; proposed protocol is not yet approved or used by a real authorized receiver. No authentic receipt, approved public key/pin, actual transfer reference or independent digest exchange was available here. Do not publish any actual receipt, key material, transfer identifiers, records or custody digest exchanges. Do not reopen the closed custodian inquiry. No new K04/K08 acceptance; combined REC8/1 remains incomplete. Neither original evidence nor verifier, commitments, canonical candidate or protected PDF was touched.
