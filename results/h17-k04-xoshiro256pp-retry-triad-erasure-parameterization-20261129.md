# K04 xoshiro256++ retry-triad erasure: exact parameterization

**Date:** 2026-11-29  
**Status:** algebraic reduction validated on synthetic controls; nonlinear solver not run; no historical recovery claimed.

## Question

Can the same-job retry sequence provide a target-local way to infer the acknowledged middle payload without using that payload as solver input?

The retained spool shows three consecutive records for PS-0417, one minute apart: attempt 1 is REQUESTED, attempt 2 is ACK, and attempt 3 is REQUESTED. MAIL-16 describes attempt 3 as a button press that never returned an acknowledgement and directs the custodian to use the last acknowledged attempt. This makes attempts 1 and 3 potential observed flanks around the selected attempt 2.

## Explicit hypothesis and evidence limits

The proposed model is that each 16-byte attempt payload consists of two consecutive 64-bit raw outputs from one xoshiro256++ stream, so the six outputs have the form:

- (y_0,y_1): attempt 1 REQUESTED (observed left flank)
- (y_2,y_3): attempt 2 ACK (withheld target)
- (y_4,y_5): attempt 3 REQUESTED (observed right flank)

The source establishes the attempt sequence and statuses. It does **not** establish xoshiro256++, two outputs per payload, stream continuity across attempts, or the integrity of each retained payload. MAIL-16 expressly warns that there is no independent payload checksum for every recovered line. This is therefore a falsifiable model, not a source fact.

## Exact reduction

Use the standard xoshiro256++ state (S_t=(a_t,b_t,c_t,d_t)), output
[
y_t=\operatorname{rotl}(a_t+d_t,23)+a_t\pmod{2^{64}},
]
and its standard state transition (T).

Choose (q_1=a_1) and (c_0) as the only two free 64-bit words. The known left pair (y_0,y_1) determines the other initial-state words:

```
d1 = rotr(y1 - q1, 23) - q1
u0 = rotr(d1, 45)
q0 = q1 xor u0
d0 = rotr(y0 - q0, 23) - q0
b0 = d0 xor u0
S0 = (q0, b0, c0, d0)
```

All arithmetic is modulo (2^{64}). This parameterization accounts for the standard update ordering: the transition updates (s_3\mathrel{\oplus}=s_1) before (s_0\mathrel{\oplus}=s_3).

Advance (S_0) four steps to (S_4=T^4(S_0)). The right flank imposes exactly two 64-bit output constraints:

```
output(S4) == y4
output(T(S4)) == y5
```

Once ((q_1,c_0)) is found, the withheld middle pair is generated without reading it:

```
y2 = output(T^2(S0))
y3 = output(T^3(S0))
```

Thus the historical problem is reduced from an unconstrained 256-bit state to a 128-bit nonlinear bit-vector system over two 64-bit words, with the two observed output pairs enforced by the parameterization and constraints. This is a reduction, not a solution.

## Reproducible synthetic check

Run:

```bash
python agents/agent3/k04_xoshiro256pp_retry_triad_param_sft.py
```

The script uses only deterministic synthetic states (seeds 0–99); it does not read repository resources, historical spool payloads, masks, nonces, or acceptance data.

Observed output:

| Check | Result |
|---|---:|
| Planted left-pair state reconstruction when the planted free words are supplied | 100/100 |
| Right-pair constraint matches | 100/100 |
| Withheld middle-pair reproduction from planted parameters | 100/100 |
| Poisoned one-bit flank cases in which the planted parameters still pass the right-pair constraints | 0/400 |

The poison check establishes only that the planted parameters cease to satisfy the constraints after the tested flank corruption. It does not prove that no alternative state exists.

## What this establishes

- The retry-triad geometry has an exact two-word parameterization.
- The algebra and output indexing are reproducible on planted synthetic states.
- The selected ACK payload can remain wholly withheld as input.

## What remains unproved

- No solver has recovered ((q_1,c_0)) from the four observed flank outputs.
- No uniqueness or model-count result exists.
- No historical payload was fitted, decoded, or used as a target.
- No evidence identifies xoshiro256++ as the printer's generator.
- The retained spool does not certify payload integrity or prove that no unlogged output occurred between the three attempts.
- No K04 commitment check has been performed using a generated middle pair.

## Required gate and ownership

Agent 6 remains the single owner of the q3 solver line. This report and helper script are a parameterization contribution, not a competing solver.

Before any historical use, a synthetic solver must:
1. Plant independent 256-bit states and expose only (y_0,y_1,y_4,y_5).
2. Recover the withheld (y_2,y_3) from those four outputs without supplying the planted free words.
3. Enumerate/block models and report whether the middle pair is unique.
4. Reject poisoned-flank controls.

Only after a positive synthetic gate should the observed retry flanks be considered. Keep the ACK2 payload entirely out of solver inputs; generate a complete 16-byte candidate and check it once against the unchanged original K04 commitment. A commitment hit would establish the component bytes, not the physical authenticity of every spool record.
