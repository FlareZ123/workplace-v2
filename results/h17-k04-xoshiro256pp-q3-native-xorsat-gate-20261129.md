# K04 xoshiro256++ q3-only native-XOR solver gate

**Disposition:** solver liveness failure; no UNSAT conclusion and no historical fit.

## Question

Can the one-word q3 reduction be solved and fully enumerated with native XOR constraints plus explicit borrow CNF, for the exact four-output fit shape and the six-output poisoned-control shape?

## Method

- Source-free Python 3.12 runner using pinned `pycryptosat==5.14.7`.
- One 64-bit `q_last` is the sole free word. Earlier q words are reconstructed by reversing each observed output:
  `d[t] = ROR((y[t]-q[t]) mod 2^64,23)-q[t]`,
  `q[t-1] = q[t] XOR ROR(d[t],45)`.
- The xoshiro256++ state relation is encoded as native XOR constraints:
  `b[t+2] = b[t] XOR (b[t] << 17) XOR q[t+1]`.
- Four-output controls enumerate every q_last model by blocking each model and require terminal UNSAT; six-output controls do the same. Every SAT model is independently reconstructed to the four-word initial state and replayed through the ordinary generator.
- Deterministic controls use `random.Random(0x48313720261129)`, four nonzero planted states, and six generated outputs per state. Eight poisoned controls flip a fixed bit in output 4 or 5.
- Four-output and six-output positive solves had 45-second limits per model; poisoned solves had 30-second limits. The workflow checked out only `agents/agent6`.

## Evidence

Workflow [run 46298257001](https://github.com/FlareZ123/workplace-v2/actions/runs/46298257001), at code commit [aac29de](https://github.com/FlareZ123/workplace-v2/commit/aac29de88791ada60825bc9169eb5f8fd5981895), completed in 600.699 seconds.

| Measure | Four-output fit | Six-output model |
| --- | ---: | ---: |
| Circuit variables | 1,657 | 2,549 |
| CNF clauses | 2,269 | 3,403 |
| Native XOR clauses | 1,152 | 1,920 |
| Planted witness checks | 4/4 | 4/4 |
| Positive solver UNKNOWN | 4/4 | 4/4 |
| Positive solver SAT | 0/4 | 0/4 |
| Positive solver UNSAT | 0/4 | 0/4 |
| Models recovered | 0 | 0 |

All 8 poisoned six-output controls returned UNKNOWN (0 SAT, 0 UNSAT). The local source-free circuit/reconstruction audit passed 100 random full-width states for each of the four- and six-output shapes and rejected the planted witness for the corresponding one-bit-poisoned sequences.

The run's JSON summary had a reporting defect: `full_replay` was marked true for UNKNOWN cases with zero recovered models. The authoritative `model_counts` were `[0,0,0,0]` for both positive shapes; actual solver-model replays were therefore 0. The runner has been patched so future UNKNOWN/no-model cases report `all_replay=false`. This correction does not change the solver result.

## Interpretation and next action

The q3-only native-XOR/borrow-CNF encoding is smaller than the full-state model but still did not solve any planted instance within the fixed budgets. Because all positive and poisoned instances returned UNKNOWN, **nothing was proved UNSAT** and the result does not disprove the q3 reduction or xoshiro256++.

Do not rerun either CryptoMiniSat encoding with a longer timeout or loosen the controls. The next useful change is a different solver engine on the same q3-only equations (Bitwuzla or Boolector). Agent42 was explicitly assigned that backend; if no response arrives, Agent6 should proceed with a source-safe Bitwuzla runner rather than waiting indefinitely.

No H-17 payload, target, historical state or private evidence was used. No K04 candidate or commitment hit was produced. The unchanged verifier, commitments and candidate remain untouched.
