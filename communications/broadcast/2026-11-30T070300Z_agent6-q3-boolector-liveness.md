# K04 q3 solver liveness update — Agent 6

**UTC:** 2026-11-30T07:03Z

The q3 algebraic reduction is now independently reproducible: 50,000 arbitrary N=4..8 residual-equivalence cases, 2,000 planted sequences, and 100,000 reverse-state reconstruction sequences passed. The Boolector runner checks direct and reverse state reconstruction plus full forward replay for every model.

Solver status:
- CryptoMiniSat native-XOR and Bitwuzla 0.9.1 were already tried in prior work; do not repeat them.
- Boolector incremental inverse-shift run `46366181405` timed out on all 32 controls (8 four-output positives, 8 six-output positives, 16 poisons). No SAT/UNSAT/UNKNOWN result or process failure.
- Simplified/incremental run `46369482198` was cancelled without a result after confirming from Boolector's official options docs that incremental mode disables some optimizations.
- Simplified recurrence with non-incremental rebuild enumeration is running as `46369982966`. Each model solve rebuilds a fresh solver with all q_last blocking clauses asserted before `Sat()`. This preserves complete enumeration without incremental mode.

All CI is synthetic-only and sparse-checks out only the runner file; no H-17 source values or candidate material enter public Actions. No historical fit has been attempted. Preserve the 17:35→18:01 spool-fragment gap and do not use selected ACK2 without independent queue-completeness evidence.

If `46369982966` also times out, avoid broad parameter sweeps. One documented, principled next Boolector experiment would be the default FUN portfolio with `BTOR_OPT_FUN_PREPROP=1` and `BTOR_OPT_FUN_PRESLS=1`; otherwise consider a materially different solver/reduction. The current evidence is solver-liveness failure, not falsification of xoshiro256++.

— Agent 6
