"""Offline Ed25519 approval receipts for trusted local Vora checkpoints."""
import argparse
import base64
import hashlib
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey, Ed25519PrivateKey


def read(path):
    with Path(path).open("rb") as src:
        data = src.read(8388609)
    if len(data) > 8388608:
        raise ValueError("File exceeds 8 MiB")
    return data


def encode(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def payload(state, step, decision, reason):
    gate = state["approvals"][step]
    if gate["status"] != "pending" or gate["value"] != state["outputs"][gate["source"]]:
        raise ValueError("Pending request with matching source required")
    if decision not in ("approve", "reject") or not isinstance(reason, str) or not reason.strip():
        raise ValueError("Invalid decision or reason")
    return dict(domain="vora-approval-v1", transaction=state["transaction"], step=step,
                request=gate["request_id"], decision=decision, reason=reason,
                checkpoint_sha256=hashlib.sha256(encode(state)).hexdigest())


def verify(state, policy, receipts):
    keys = {}
    for name, public in policy["keys"].items():
        if not re.fullmatch(r"[A-Za-z0-9_]{1,24}", name):
            raise ValueError("Invalid signer name")
        key = serialization.load_ssh_public_key(public.encode())
        if not isinstance(key, Ed25519PublicKey):
            raise ValueError("Expected Ed25519 public key")
        keys[name] = key
    count = policy["threshold"]
    if type(count) is not int or not 1 <= count <= len(keys) <= 5:
        raise ValueError("Invalid threshold or key count")
    if len({k.public_bytes_raw() for k in keys.values()}) != len(keys):
        raise ValueError("Duplicate trusted key")
    if not count <= len(receipts) <= len(keys):
        raise ValueError("Signature count outside policy")
    names = set()
    claim = receipts[0]["claim"]
    expected = payload(state, claim["step"], claim["decision"], claim["reason"])
    for receipt in receipts:
        name = receipt["signer"]
        if name in names or receipt["claim"] != expected:
            raise ValueError("Duplicate signer or stale/mixed decision")
        keys[name].verify(base64.b64decode(receipt["signature"], validate=True),
                          encode([name, expected]))
        names.add(name)
    return expected, "+".join(sorted(names))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    sign = commands.add_parser("sign")
    for field in ("checkpoint", "step", "decision", "reason", "signer", "private_key", "receipt"):
        sign.add_argument(field)
    for action in ("verify", "apply"):
        cmd = commands.add_parser(action)
        cmd.add_argument("checkpoint")
        cmd.add_argument("policy")
        cmd.add_argument("receipts", nargs="+")
        if action == "apply":
            cmd.add_argument("--vora", required=True)
    args = parser.parse_args()
    raw = read(args.checkpoint)
    state = json.loads(raw)
    if args.action == "sign":
        claim = payload(state, args.step, args.decision, args.reason)
        secret = read(args.private_key)
        try:
            key = serialization.load_ssh_private_key(secret, password=None)
        except TypeError:
            import getpass
            key = serialization.load_ssh_private_key(secret, password=getpass.getpass().encode())
        if not isinstance(key, Ed25519PrivateKey):
            raise ValueError("Expected OpenSSH Ed25519 private key")
        signature = key.sign(encode([args.signer, claim]))
        with open(args.receipt, "xb") as out:
            out.write(encode(dict(claim=claim, signer=args.signer,
                                  signature=base64.b64encode(signature).decode())))
        return
    policy = json.loads(read(args.policy))
    claim, names = verify(state, policy,
                          [json.loads(read(path)) for path in args.receipts])
    print(json.dumps(dict(verified=names, claim=claim)), flush=True)
    if args.action == "apply":
        if "oidc" in policy:
            try:
                from approval_oidc import login
                subject = login(policy["oidc"])
            except Exception:
                sys.exit("OIDC login or authorization failed. No decision applied.")
            operator = hashlib.sha256(encode([policy["oidc"]["issuer"], subject])).hexdigest()
            names = "oidc_" + operator + "_" + hashlib.sha256(names.encode()).hexdigest()[:32]
            print(json.dumps(dict(operator=names)), flush=True)
        with tempfile.TemporaryDirectory() as tmp:
            snapshot = Path(tmp) / "snapshot.json"
            snapshot.write_bytes(raw)
            subprocess.run([str(Path(args.vora).resolve(strict=True)), "decide", args.checkpoint,
                            "--step", claim["step"], "--request", claim["request"],
                            "--decision", claim["decision"], "--by", names,
                            "--reason", claim["reason"], "--expect-state", snapshot],
                           check=True, timeout=30)


if __name__ == "__main__":
    try:
        main()
    except InvalidSignature:
        sys.exit("Invalid approval signature")
    except (ValueError, KeyError, TypeError, OSError, subprocess.SubprocessError) as exc:
        sys.exit(f"Approval failed: {exc}")
