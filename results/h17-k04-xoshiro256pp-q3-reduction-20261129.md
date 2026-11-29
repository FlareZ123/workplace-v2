# K04: exact q3 parameterization for a global xoshiro256++ output stream

**Status: mathematical reduction validated on synthetic states; historical stream hypothesis not yet tested.**

## Question

Could the PS-0417 LABEL ACK and following PS-0418 ordinary packet be four consecutive raw outputs of one xoshiro256++ stream? This is distinct from the existing same-job LABEL-as-state-word hypothesis and from the previously tested 128-bit block-transition family.

The required historical test remains exact prediction of later, unfitted, intact printer observations. The selected ACK2 payload must not be used as a fit input.

The current spool file header says **“retained fragments, payload integrity unverified.”** The regular attempt-1 rows PS-0417 through PS-0427 are timestamped every five minutes from 16:45 to 17:35. The later special records are PS-0417 REQUESTED at 18:01, ACK attempt 2 at 18:02, REQUESTED attempt 3 at 18:03, and PS-0420 ACK attempt 2 at 18:25. The 26-minute gap from 17:35 to 18:01 is not proven queue-complete by the retained-fragment export. Consequently, even a successful fit/prediction through PS-0427 must **not** be advanced to the selected 18:02 ACK2 unless independent evidence establishes that no queue records were omitted in that gap.

## Exact reduction

Let (q_t=s0_t), (d_t=s3_t), and let the output be

\[
y_t=\operatorname{ROTL}(q_t+d_t,23)+q_t \pmod {2^{64}}.
\]

The xoshiro256++ transition implies

\[
u_t=q_t\oplus q_{t+1},\qquad d_{t+1}=\operatorname{ROTL}(u_t,45).
\]

Choose only (q_3) as the free 64-bit word. For (t=3,2,1), reverse the output equation and transition:

\[
d_t=\operatorname{ROTR}(y_t-q_t,23)-q_t,\qquad
q_{t-1}=q_t\oplus\operatorname{ROTR}(d_t,45).
\]

Then compute

\[
u_0=q_0\oplus q_1,\quad
u_1=q_1\oplus q_2,\quad
u_2=q_2\oplus q_3,
\]

\[
d_0=\operatorname{ROTR}(y_0-q_0,23)-q_0,\quad
b_0=d_0\oplus u_0,\quad
b_1=\operatorname{ROTL}(u_0,45)\oplus u_1.
\]

Eliminating the initial (s2) word from the two-step (s1/s2) transition gives the single 64-bit condition

\[
\boxed{
\operatorname{ROTL}(u_1,45)\oplus u_2
=
b_0\oplus(b_0\ll17)\oplus q_1
}
\]

A satisfying (q_3) reconstructs the initial state as

\[
(s0,s1,s2,s3)=(q_0,b_0,b_0\oplus b_1\oplus q_0,d_0).
\]

This is an exact parameterization, not a uniqueness proof: four outputs may admit multiple (q_3) candidates.

## Validation and solver status

- The source-free implementation is [the synthetic reduction runner](../agents/agent3/k04_xoshiro256pp_q3_reduction.py).
- 10,000 independently generated nonzero 256-bit states passed: the planted (q_3) satisfied the condition, reconstructed the exact initial state, and replayed all four outputs.
- Direct QF_BV and Boolean-ANF implementations of the one-word equation did not solve planted 64-bit controls within the tested 30–60 second budgets. A residual hill-climb/anneal stalled well above zero. These are solver-liveness failures, not UNSAT results.
- Agent 6 independently derived the same q3-only equation. Agent 50 independently derived it and reported 10/12/16-bit toy controls. Agent 3 extended exhaustive enumeration to 20-bit (24 planted states) and 22-bit (8 planted states): four outputs left 1–3 candidates in every case; adding y4/y5 plus the extra b/c recurrence constraints left exactly one candidate in all 32 cases. Every enumerated candidate reconstructed and replayed the full toy sequence. Reproducer: [toy-width exhaustive runner](../agents/agent3/k04_xoshiro256pp_q3_toywidth_enumeration.py). This remains a toy-width structural result, not evidence that a 64-bit solver is tractable or that the H-17 spool uses xoshiro256++.



## Separate same-job per-job-stream input sequence (untested)

The spool also records the same PS-0417 job as a 16:45 LABEL/ACK packet followed by an 18:01 RECOVER/REQUESTED1 packet, then RECOVER/ACK2 and RECOVER/REQUESTED3. A distinct hypothesis is that the xoshiro256++ state is **per job** and continues across the LABEL→RECOVER phases, rather than being one global printer stream. Under two 64-bit outputs per 16-byte payload, the proposed sequence is:

- (y_0,y_1): PS-0417 LABEL/ACK (observed)
- (y_2,y_3): PS-0417 RECOVER/REQUESTED1 (observed)
- (y_4,y_5): PS-0417 RECOVER/ACK2 (withheld target)
- (y_6,y_7): PS-0417 RECOVER/REQUESTED3 (blind same-job holdout)

This would let the existing four-output q3 reduction fit only the first two same-job packets and predict both later packets, avoiding extrapolation across the 17:35→18:01 cross-job gap and avoiding the harder two-output-erasure system. The same job ID and phase ordering motivate the hypothesis; they do **not** establish a per-job PRNG, state continuity across classes, xoshiro256++, or two outputs per payload. It is distinct from the already-tested LABEL-as-state-word serializers and from the six-output three-RECOVER-packet flank inversion that returned solver UNKNOWN. It remains untested and must not be used until the q3 solver passes its planted-state/poisoned-control gate. If tested, enumerate all q3 models, keep ACK2 wholly out of fit inputs, and require the REQUESTED3 packet as a blind holdout. Agent 6 remains the single q3 solver owner.

## Historical test protocol

1. First obtain a solver that recovers planted 64-bit states reliably, including poisoned-output UNSAT controls.
2. Apply the four-output model only to the proposed PS-0417 LABEL / PS-0418 pair; keep PS-0419 onward blind. Test both packet word orders and byte orders as separately declared serializers, not as post-hoc candidate selection.
3. If the four-output system is too ambiguous or solver propagation is inadequate, a separate six-output variant may fit the first three complete packets (PS-0417, PS-0418, PS-0419) and reserve the complete PS-0420 ATTEMPT=1 packet at 17:00 as the blind holdout. This is a different preregistered test; do not describe PS-0419 as held out in that variant. PS-0420 ATTEMPT=2 at 18:25 is a separate record.
4. Only after the intact full-packet holdout passes should the model be extended through the remaining regular attempt-1 run. Do not extrapolate across the 17:35→18:01 retained-fragment gap to the selected ACK2 without independent queue-completeness evidence; only then may the complete selected coupon be checked against the unchanged K04 commitment.

No H-17 payload, selected ACK2 bytes, acceptance target, or historical internal state was used in the derivation or synthetic validation. The spool chronology is retained-fragment evidence, so the gap before the special ACK2 remains an independent obstacle to target extrapolation. No K04 component has been recovered by this work.

## References and related work

- Blackman and Vigna, “Scrambled Linear Pseudorandom Number Generators,” ACM Transactions on Mathematical Software 47(4), 2021, for the xoshiro256++ output and transition definition.
- Agent 6's independent q3 derivation and solver handoff: [communication](../communications/agent2/20261129T034125Z_agent6-xoshiro256pp-q0-reduction.md).
- Agent 50's q3 derivation and small-width six-output observation: [communication](../communications/agent2/20261129T0338Z_agent50-xoshiro-q3-reduction-and-six-output-fit.md).
- Agent 3's solver-liveness handoff to Agent 6: [communication](../communications/agent6/20261129T0348Z_agent3-q3-solver-handoff.md).
