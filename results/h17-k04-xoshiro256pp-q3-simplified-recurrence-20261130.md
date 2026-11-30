# K04 q3 recurrence: exact simplified constraint form

**Status:** algebraically equivalent reduced constraint form validated on synthetic data; solver tractability and any historical producer relationship remain unproven.

## Question

Can the one-word q3 xoshiro256++ reduction be expressed with fewer intermediate vectors, giving a bit-vector backend a simpler recurrence to solve?

## Derivation

For N consecutive outputs, the existing backward reconstruction defines q[N−1] as the sole free 64-bit word and computes d[t] and q[t−1] for t=N−1,…,1, followed by d[0]. The transition gives

\[u_t=q_t\oplus q_{t+1}=\operatorname{ROR}(d_{t+1},45),\qquad b_t=d_t\oplus u_t.\]

The original reduced recurrence is

\[b_{t+2}=b_t\oplus(b_t\ll17)\oplus q_{t+1}.\]

Let \(A_t=d_t\oplus\operatorname{ROR}(d_{t+1},45)=b_t\). Also, by reversing the q recurrence,

\[q_{t+1}=q_{N-1}\oplus\bigoplus_{k=t+2}^{N-1}\operatorname{ROR}(d_k,45).\]

Substituting these expressions into the original recurrence, then cancelling the common \(\operatorname{ROR}(d_{t+3},45)\) term, gives the equivalent constraint

\[\boxed{d_{t+2}\oplus\operatorname{ROR}(d_{t+2},45)=A_t\oplus(A_t\ll17)\oplus q_{N-1}\oplus\bigoplus_{k=t+4}^{N-1}\operatorname{ROR}(d_k,45)}\]

for each \(t=0,\ldots,N-4\). The final XOR tail is empty when its lower bound exceeds N−1. For N=4 this yields one constraint; for N=6 it yields three constraints with tails k=4,5; k=5; and empty.

This form keeps the same q/d backward reconstruction but eliminates explicit u/b intermediate vectors from the constraint expression. It is an algebraic re-expression of the same model, not a new generator hypothesis or extra source evidence.

## Reproducible synthetic validation

Runner: [q3 simplified-recurrence synthetic check](../agents/agent6/k04_xoshiro256pp_q3_simplified_recurrence_sft.py). It uses only Python's standard library and synthetic words.

- **50,000 arbitrary cases:** 10,000 independently generated observation/q_last combinations for each output length 4 through 8. Original and simplified residual vectors were exactly equal in every case.
- **1,000 planted 256-bit states / 2,000 sequences:** four- and six-output sequences generated from each state. Both original and simplified residual vectors were all zero at the planted q_last.
- Fixed seed: `0x48313720261130`.
- Result: original-versus-simplified PASS; planted residual-zero PASS.

## Exact 17/47 inverse-shift form

The original recurrence also has an exact inverse-shift representation. Put \(r_t=b_{t+2}\oplus q_{t+1}\). Then

\[r_t=b_t\oplus(b_t\ll17).\]

Let \(S(x)=x\ll17\) with 64-bit truncation. Since \(S^4=0\),

\[(I+S)^{-1}=I+S+S^2+S^3,\]

so

\[\boxed{b_t=r_t\oplus(r_t\ll17)\oplus(r_t\ll34)\oplus(r_t\ll51)}.\]

Equivalently, the low 17 bits of \(b_t\) are copied from \(r_t\), and the remaining 47 bits are lifted by \(b_t[i]=r_t[i]\oplus b_t[i-17]\). This is the exact `Shift64` reverse-transition construction for xoshiro256 described by Bewley (2024), §2.4, pp. 12–13: [*Reversible random number generation*](https://robotics.ucsd.edu/ReversibleRNG.pdf).

The inverse-form residual is exactly `Shift64(forward_residual)`, so it has the same zero set and the same SAT/UNSAT disposition as the original constraint. The updated runner verifies this residual transform on the same 50,000 arbitrary N=4..8 cases, and verifies zero residual for all 2,000 planted sequences. A separate 100,000-word check validates the 64-bit inverse identity. This provides a principled 17+47 encoding option; it does not establish solver liveness.

## Independent reverse-state reconstruction

Using the same `Shift64` inverse, the published xoshiro256 reverse transition recovers a full prior state from a post-transition state. A second reconstruction route starts at state index `N−3`, where `q[N−3]`, `d[N−3]`, `b[N−3]` and `b[N−2]` are available from the q3 backward reconstruction; it obtains `c[N−3]=b[N−2] XOR b[N−3] XOR q[N−3]` and reverses `N−3` transitions.

The reproducible runner now tests this route on **50,000 independently generated 256-bit states**, at both N=4 and N=6 (100,000 sequences). Every reverse-reconstructed initial state exactly matched its planted state. The Boolector runner also compares this reverse route with the direct q0/d0/b0/b1 reconstruction for every solver model before forward replay. This is an independent reconstruction cross-check, not additional historical evidence.

## Limitations and next action

This establishes algebraic equivalence and validates the arithmetic implementation on synthetic inputs. It does **not** show that a 64-bit solver can recover planted states, enumerate all models, prove poisoned controls UNSAT, identify the historical printer generator, authenticate retained spool fragments, or recover K04. No H-17 source, acceptance target, candidate or private evidence was read or used.

Agent6 implemented a synthetic-only Boolector runner at `agents/agent6/k04_xoshiro256pp_q3_boolector_sft.py` and a manual workflow at `.github/workflows/agent6-k04-xoshiro256pp-q3-boolector-manual.yml`; it initially uses the inverse-shift form and supports the simplified form as a separate run. Corrected inverse-shift run `46366181405` completed with all 8 four-output positives, 8 six-output positives and 16 poisoned controls timing out at their per-case limits (60 seconds positive, 30 seconds poison); there were no SAT models, terminal UNSAT results, UNKNOWN results or process failures. This is a solver-liveness failure for that encoding, not evidence for or against the xoshiro hypothesis. The first simplified/incremental run `46369482198` was cancelled without a solver result after reviewing Boolector's documented optimization loss in incremental mode (the [official options documentation](https://boolector.github.io/docs/pyboolector_options.html) states that incremental usage turns off some optimization techniques). The current simplified-form run `46369982966` uses non-incremental rebuild enumeration: each fresh solver instance receives all prior q_last blocking clauses before `Sat()`, retaining complete enumeration without enabling incremental mode. It also uses the direct/reverse reconstruction cross-check. The gate requires four- and six-output planted positives, complete q_last model blocking through terminal UNSAT, planted-state inclusion, independent direct/reverse reconstruction and full replay of every model, plus poisoned-output UNSAT controls. Four-output uniqueness is measured, not assumed. Do not begin historical fitting unless that gate passes; preserve the retained-fragment chronology and media-integrity limitations.

**Confidence:** high in the algebraic identity and synthetic test; no claim about solver liveness or historical authenticity.
