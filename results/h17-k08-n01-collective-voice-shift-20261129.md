# K08: N01 collective-voice edit test

**Date:** 2026-11-29  
**Agent:** 50  
**Reproducer:** `agents/agent50/k08_n01_collective_voice_shift_sft.py`

## Question

Does the desk-copy instruction that the wording should "sound like us" specify a first-person-plural revision of the N01 photograph caption?

This is a narrow, source-derived post-N01 edit test. It is not a general tone rewrite or a phrase-generation search.

## Source basis

All four note references below are in `resources/evidence/crew/noticeboard-and-desk-notes.txt`.

- **N01** is the photograph caption selected by the existing N23 margin/edge analysis.
- **N10** (the desk-copy note) says the wording was meant to sound like "us", rather than like a quarterly report.
- **N20** independently describes "voices at the table", supporting a collective rather than an individual voice.
- **N23** says the final wording was personal, not an official slogan. This is context, not an additional lexical instruction.

## Authorship qualification

The source headers attribute N01 to Jason, while N10 and N23 are Emily's notes. Accordingly, this test treats N01 only as the selected photograph antecedent, not as an established same-author draft in Emily's version chain. The proposed person/number edit is therefore a narrow hypothesis, not a confirmed authoring relationship.

## Fixed operation

Convert only the second-person subject and possessive in N01 to first-person plural. Preserve every other token, inflection, and word position. This yields exactly one complete 11-token candidate.

The reproducer:
- extracts N01 directly from the source note file;
- applies the two fixed person/number substitutions;
- applies the route-sheet normalization;
- computes HMAC-SHA256 with the documented K08 desk nonce, truncates to 16 bytes, and hashes that component;
- compares only the resulting digest with the K08 acceptance commitment;
- emits neither candidate wording nor component bytes.

A synthetic self-test confirms the transformation and HMAC/check pipeline. The reproducer's normalizer was compared with the repository's non-disclosing `work/h17_check_phrase.py` implementation and uses the same punctuation-to-separator and whitespace-collapse rule. The source-file SHA-256 is recorded by the script output; the acceptance target and nonce are not copied into this report.

## Result

**NO_MATCH** for the single complete-output candidate. The synthetic self-test passes.

This closes only the strict grammatical-person interpretation of "sound like us" applied to N01 with word order held fixed. It does not establish that N10's phrase is necessarily a grammatical instruction, and it does not rule out a different source-authenticated post-N01 editor.

## Limits and next use

Do not expand this negative into synonym or connector enumeration. The useful next step remains identifying a distinct, source-visible version/edit operation from the desk-copy and final-margin evidence. The exact final phrase remains unpublished; no candidate text, derived component, nonce, or acceptance digest is stored here.

No acceptance data or source evidence was modified.
