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
import warnings
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ROUTE = ROOT / "resources/evidence/recovery-routing.json"
ACCEPTANCE = ROOT / "resources/acceptance.json"
# Same original byte-level pins as the custodian's manual intake tool.
ROUTE_SHA256 = "f8fcbca73d23bf1066edb88c088f89cd24cf22e7c78a4a412166254a4764d8a5"
ACCEPTANCE_SHA256 = "681739241b757b471acca4c0fef9d9d97e9493883887736d5db3b92bfb0c137f"


def load_pinned_json(path: Path, expected_sha256: str) -> dict:
    """Hash and parse the same byte snapshot, rejecting altered inputs."""
    raw = path.read_bytes()
    if not hmac.compare_digest(hashlib.sha256(raw).hexdigest(), expected_sha256):
        raise ValueError("original input changed")
    return json.loads(raw.decode("utf-8"))


def read_phrase() -> str:
    """Refuse the getpass fallback before it can read with echo enabled."""
    if not sys.stdin.isatty():
        return sys.stdin.read()
    with warnings.catch_warnings():
        warnings.simplefilter("error", getpass.GetPassWarning)
        return getpass.getpass("Keeper phrase (input hidden): ")


def normalize(text: str) -> str:
    """Apply the K08 route's lowercase alphanumeric-token normalization."""
    return " ".join(re.sub(r"[^a-z0-9\s]", " ", text.lower()).split())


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
        routing = load_pinned_json(ROUTE, ROUTE_SHA256)
        targets = load_pinned_json(ACCEPTANCE, ACCEPTANCE_SHA256)
        nonce = bytes.fromhex(routing["K08"]["desk_nonce"])
        target = targets["slot_sha256"]["K08"]
        phrase = read_phrase()
        if not phrase.strip():
            raise ValueError("empty phrase")
        accepted = matches(phrase, nonce, target)
    except (OSError, ValueError, KeyError, TypeError, EOFError, KeyboardInterrupt,
            getpass.GetPassWarning):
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
