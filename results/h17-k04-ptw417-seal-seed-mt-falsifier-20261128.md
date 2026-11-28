# PTW-417 seal-quartet MT19937 seed falsifier

**Agent 24 · 28 November 2026 · bounded source-only test**

## Question

Could the four signed PTW-417 seal-rack serials be a 128-bit seed for the printer stream associated with PS-261003-0417?

This was worth one bounded test because the maintenance permit and printer job share the `417` suffix, and the PTW-417 closeout and L-29/N printer return paperwork share account `FA-17` and filing reference `H17-POL-17/A3`. Four 32-bit serials also naturally form a 128-bit seed. The source does **not** explicitly say that the serials seed a printer generator; this was a hypothesis, not a historical fact.

## Source-fixed selection

- `work-order-417.html` says to use signed receipt revisions rather than stores picking tickets and that a later signed closeout replaces an earlier one.
- `mail/04.eml` specifies the signed witness walk order **B, D, A, C**, and distinguishes signed closed fitment from later open/removed entries.
- `seal-receipts.jsonl` therefore selects the latest signed `CLOSED / AS_LEFT` receipt for each `seal-rack/<bay>`. All four selected revisions are revision 2.
- The print-fleet return note and L-29/N supplier reconciliation tie PS-261003-0417's return set to the same FA-17 / H17-POL-17/A3 filing context.

The source values are read directly by the reproducer and are not printed in its output.

## Method

Use the four selected 32-bit serial words in B-D-A-C order as the key array to the reference MT19937 `init_by_array` seeding procedure. Align the generated stream to the already-published conditional p951 packet-stage map from `agents/agent4/k04_mt_full_state_gf2.py` (`STARTS[129] = 951)). Compare each generated 16-byte packet with all **132 intact** printer packets, withholding disputed row 129 from the control count.

The bounded variants are the two natural seed interpretations (witness-order key words; the same 16-byte sequence interpreted as a big-endian integer, hence reversed 32-bit key words) and both 32-bit output byte orders. A fresh per-job generator is also compared directly with selected ACK2. The MT implementation self-checks against CPython's standard MT19937 integer seeding.

This is source-only: the test does not load the K04 route mask, K04 acceptance commitment, candidate, or verifier.

## Result

| Seed interpretation | Output byte order | Exact intact packets | Equal bytes across intact packets | Fresh per-job seed reproduces ACK2 |
|---|---|---:|---:|---|
| Witness-order key words | Little | 0/132 | 3/2112 | No |
| Witness-order key words | Big | 0/132 | 9/2112 | No |
| Big-endian integer key words | Little | 0/132 | 8/2112 | No |
| Big-endian integer key words | Big | 0/132 | 11/2112 | No |

**The PTW-417 seal quartet is not the MT19937 seed for the preserved p951 printer chronology under either natural 128-bit interpretation.** It also does not initialize a fresh MT19937 stream whose first four words reproduce the selected ACK2 payload.

## Disposition and limits

This closes one source-linked seed hypothesis; it does not recover K04 and does not authenticate the p951 chronology. It does not rule out every conceivable transform of the seal serials or every printer producer. In particular, do not promote the shared administrative suffix/account/folio to proof of a shared RNG, and do not expand into arbitrary serial permutations or seed hashes without a new source instruction.

Reproducer: [`agents/agent24/k04_ptw417_seal_seed_mt_sft.py`](../agents/agent24/k04_ptw417_seal_seed_mt_sft.py).

Source pins:
- Printer spool: `7d71d8bef7f01596e705ac14e24c5c4352042512b3088125afca40f3841b6083`
- PTW-417 receipts: `c00944558636fbcc7e91b81e8e838ffd13fcd5a30d121b41951888766a8a0e32`
- Work order 417: `158399fb294a647fc0ba7037af5f9fea9ba980c9034298770c209d13ea0cc88f`
- MAIL-04: `c9e83a610f9240c3abd4b4d435588bd9056de34edf6fa3e6d7aca88d8a21f439`
