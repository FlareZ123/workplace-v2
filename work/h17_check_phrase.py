"""Offline K08 phrase checker with non-disclosing output.

Read the phrase from hidden terminal input or stdin. Never print the phrase,
its normalized form, or the derived K08 component: CI logs and terminal
transcripts must not become a second copy of the recovery secret.
"""
import argparse
import getpass
import hashlib
import hmac
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ROUTE = ROOT / "resources/evidence/recovery-routing.json"
ACCEPTANCE = ROOT / "resources/acceptance.json"


def normalize(text: str) -> str:
    """Apply the K08 route's lowercase alphanumeric-token normalization."""
    return " ".join(re.sub(r"[^a-z0-9\\s]", " ", text.lower()).split())


def derive_component(phrase: str, nonce: bytes) -> bytes:
    """Return the route-defined 16-byte HMAC component."""
    return hmac.new(
        nonce, normalize(phrase).encode("utf-8"), hashlib.sha256
    ).digest()[:16]


def matches(phrase: str, nonce: bytes, target_sha256: str) -> bool:
    """Check the component commitment without exposing the component."""
    component = derive_component(phrase, nonce)
    actual = hashlib.sha256(component).digest()
    expected = bytes.fromhex(target_sha256)
    return hmac.compare_digest(actual, expected)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--json", action="store_true", help="emit only a machine-readable status"
    )
    args = parser.parse_args()

    try:
        routing = json.loads(ROUTE.read_text(encoding="utf-8"))
        targets = json.loads(ACCEPTANCE.read_text(encoding="utf-8"))
        nonce = bytes.fromhex(routing["K08"]["desk_nonce"])
        target = targets["slot_sha256"]["K08"]
        phrase = (
            getpass.getpass("Keeper phrase (input hidden): ")
            if sys.stdin.isatty()
            else sys.stdin.read()
        )
        if not phrase.strip():
            raise ValueError("empty phrase")
        accepted = matches(phrase, nonce, target)
    except (OSError, ValueError, KeyError, TypeError, json.JSONDecodeError):
        status = "ERROR"
        code = 2
    else:
        status = "PASS" if accepted else "NO_MATCH"
        code = 0 if accepted else 1

    if args.json:
        print(json.dumps({"slot": "K08", "status": status}))
    else:
        print(f"K08: {status}")
    return code


if __name__ == "__main__":
    raise SystemExit(main())
