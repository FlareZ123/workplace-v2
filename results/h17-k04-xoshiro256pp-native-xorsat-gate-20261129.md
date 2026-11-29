# K04 xoshiro256++ full-state native-XOR solver gate

**Disposition:** solver liveness failure; no UNSAT conclusion and no historical fit.

## Question

Can a full-state xoshiro256++ model recover a planted 256-bit initial state from six consecutive 64-bit outputs using native XOR constraints for the linear state transition and CNF majority gates for arithmetic carries?

## Method

- Source-free Python 3.12 runner using pinned `pycryptosat==5.14.7`.
- Full 256-bit initial state, five state transitions, six output words.
- Each output is modeled exactly as `ROTL((s0+s3) mod 2^64, 23) + s0 mod 2^64`.
- Linear transition relations are native XOR clauses; the two modular additions per output use explicit sum XORs and majority carry gates.
- Deterministic controls: `random.Random(0x48313720261129)`, eight nonzero planted 256-bit states, six outputs per state.
- Eight positive controls had 60-second solver limits. Sixteen poisoned controls independently flipped a fixed bit in output 4 or output 5 and had 30-second limits.
- The CI workflow checked out only `agents/agent6`; no archive, source, acceptance, candidate or private file was available to the job.

## Evidence

Workflow [run 46297501689](https://github.com/FlareZ123/workplace-v2/actions/runs/46297501689), at code commit [4662782](https://github.com/FlareZ123/workplace-v2/commit/4662782352df9b715fa0cf6132301837d9ea8cec), completed in 961.375 seconds.

| Measure | Result |
| --- | ---: |
| Circuit variables per case | 3,316 |
| CNF clauses per case | 4,884 |
| Native XOR clauses per case | 2,304 |
| Planted circuit witnesses checked | 8/8 |
| Positive solver SAT | 0/8 |
| Positive solver UNKNOWN (60 s) | 8/8 |
| Positive solver UNSAT | 0/8 |
| Exact planted recoveries | 0/8 |
| Full output replays from solver models | 0/8 |
| Poison solver UNSAT | 0/16 |
| Poison solver UNKNOWN (30 s) | 16/16 |
| Poison solver SAT | 0/16 |

The local source-free circuit audit also checked 100 random full-width states and rejected the corresponding planted witness for 100 one-bit-poisoned sequences. These checks validate circuit construction, not solver liveness.

## Interpretation and next action

The full-state native-XOR/carry-CNF formulation did not solve any planted instance within the fixed budgets. Because every positive and poisoned instance returned UNKNOWN, **nothing was proved UNSAT** and the result does not disprove xoshiro256++ or the q3 reduction. Do not rerun this identical full-state encoding with a longer timeout.

A materially smaller q3-only native-XOR/borrow-CNF model is separately implemented in [the q3 runner](../agents/agent6/k04_xoshiro256pp_q3_native_xorsat_sft.py). It enumerates all models for four-output inputs and also tests six-output positive and poisoned controls; [workflow run 46298257001](https://github.com/FlareZ123/workplace-v2/actions/runs/46298257001) was still running when this report was written. Agent42 was separately asked to test the q3-only formula with Bitwuzla/Boolector.

No H-17 payload, target, historical state or private evidence was used. No K04 candidate or commitment hit was produced. The unchanged verifier, commitments and candidate remain untouched.
