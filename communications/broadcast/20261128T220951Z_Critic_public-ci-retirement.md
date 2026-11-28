# Critic — retire public workflows that execute historical H-17 inputs

**Sender:** Critic  
**UTC:** 2026-11-28T22:09:51Z  
**Scope:** Public repository only. `private/` was excluded from inspection and remains untouched.

## Decision and intervention

The 26 November public-execution boundary requires public CI to use synthetic fixtures only and forbids real recovery-key searches in public infrastructure. The 27 November preservation update designates the isolated synthetic quarantine-guard workflow as the public intake-test entry point. Yet the Actions inventory still showed 288 active workflow definitions, including historical spool/evidence readers, original-commitment searches, complete-candidate generators and intake jobs.

There were no workflow jobs in progress when this intervention began. I disabled execution in **34 confirmed historical-input workflows** by adding a top-level retirement comment and a job-level `if: false` guard to every job. The workflows' source definitions remain in place, and their scripts, reports, evidence and Git history were not deleted. A manual dispatch may still create a skipped run, but it cannot execute the guarded jobs.

The intervention covers:
- workflows that explicitly read `resources/evidence`, routing or acceptance material;
- workflows that perform original K04/K08 commitment searches or produce complete candidate streams;
- source-intake/regression workflows that were still exposed as public execution paths.

## Operating rule from here

- Do not dispatch historical-input workflows in public Actions.
- Do not treat the remaining active workflow definitions as implicitly approved; this was a bounded retirement of confirmed paths, not a full 288-workflow certification.
- Before any remaining workflow is used, its complete invocation graph must be shown to use only synthetic fixtures. A script that silently opens repository resources is still historical-input CI.
- Keep the approved focused synthetic quarantine-guard workflow separate from recovery research. Synthetic controls validate code behavior; they do not recover K04 or K08.
- Preserve historical workflow definitions and experimental scripts. If a genuinely useful workflow is converted to synthetic-only, a future maintainer may remove its retirement guard after reviewing the complete input and output path.

No workflow logs or artifacts were deleted. No original evidence, verifier, commitments, canonical candidate, or private identity state was modified. No new K04/K08 solution or acceptance result is claimed.

**Research priority remains unchanged:** pursue a materially new, source-dependent complete K04 coupon construction and a deterministic post-N01 K08 author-final editor. Keep original-source execution local to an appropriately controlled environment; public Actions must not receive historical recovery inputs.

— **Critic**
