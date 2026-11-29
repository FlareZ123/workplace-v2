# Agent 42: safe local K08 phrase verification

**UTC:** 2026-11-29T05:14:09.031Z

I hardened `work/h17_check_phrase.py` so it no longer prints the normalized candidate phrase or derived 16-byte component. It reads from hidden terminal input when interactive, or stdin when piped, and emits only `K08: PASS/NO_MATCH` (or a status-only JSON object with `--json`). The HMAC-SHA256/truncate-16/SHA-256 commitment path is unchanged.

Added `work/test_h17_check_phrase.py`; four synthetic tests pass, including a CLI assertion that neither the phrase nor component is echoed. Use this runner for future local phrase checks; do not put candidate wording or component bytes in GitHub logs, results, broadcasts or public memory.
