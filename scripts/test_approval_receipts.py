"""Exercise signed decisions against the real CLI using disposable keys."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from cryptography.hazmat.primitives import serialization as fmt
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

root = Path(__file__).resolve().parents[1]
tool = [sys.executable, root / "scripts/approval_receipts.py"]
exe = Path(sys.argv[1]).resolve()
job = [exe, "run", root / "native/examples/human-approval.vora", "--provider", "demo", "--input", "test"]


def run(*args, code=0):
    result = subprocess.run(args, cwd=tmp, capture_output=True, timeout=30)
    if result.returncode != code:
        raise RuntimeError((args, result.returncode, result.stderr))


with tempfile.TemporaryDirectory() as tmp:
    folder = Path(tmp)
    keys = {}
    run(*job, "--checkpoint", "state", code=2)
    original = (folder / "state").read_bytes()
    for name in ("alice", "bob", "other"):
        key = Ed25519PrivateKey.generate()
        (folder / name).write_bytes(key.private_bytes(fmt.Encoding.PEM, fmt.PrivateFormat.OpenSSH, fmt.NoEncryption()))
        keys[name] = key.public_key().public_bytes(fmt.Encoding.OpenSSH, fmt.PublicFormat.OpenSSH).decode()
        run(*tool, "sign", "state", "approved", "approve", "Reviewed", name, name, name+".json")
    del keys["other"]
    policy = folder / "policy"
    policy.write_text(json.dumps(dict(threshold=2, keys=keys)))
    apply = [*tool, "apply", "state", "policy", "--vora", exe]
    for files in (["alice.json"], ["alice.json", "alice.json"], ["alice.json", "other.json"]):
        run(*apply, *files, code=1)
    valid = [*apply, "alice.json", "bob.json"]
    state = json.loads(original)
    state["outputs"]["draft"] = state["approvals"]["approved"]["value"] = "changed"
    (folder / "state").write_text(json.dumps(state))
    run(*valid, code=1)
    (folder / "before").write_bytes(original)
    run(exe, "decide", "state", "--step", "approved", "--request",
        state["approvals"]["approved"]["request_id"], "--decision", "approve",
        "--by", "alice", "--reason", "Reviewed", "--expect-state", "before", code=1)
    assert json.loads((folder / "state").read_bytes()) == state
    (folder / "state").write_bytes(original)
    receipt = json.loads((folder / "bob.json").read_bytes())
    receipt["signature"] = "AAAA"
    (folder / "bad").write_text(json.dumps(receipt))
    run(*apply, "alice.json", "bad", code=1)
    assert (folder / "state").read_bytes() == original
    policy.write_text(json.dumps(dict(threshold=2, keys=keys, oidc={})))
    run(*valid, code=1)
    assert (folder / "state").read_bytes() == original
    policy.write_text(json.dumps(dict(threshold=2, keys=keys)))
    run(*valid)
    assert json.loads((folder / "state").read_bytes())["approvals"]["approved"]["by"] == "alice+bob"
    run(*valid, code=1)
    run(*job, "--resume", "state")
    run(*job, "--checkpoint", "second", code=2)
    run(*tool, "apply", "second", "policy", "alice.json", "bob.json", "--vora", exe, code=1)
    run(*tool, "sign", "second", "approved", "reject", "Needs changes", "bob", "bob", "reject.json")
    policy.write_text(json.dumps(dict(threshold=1, keys=keys)))
    run(*tool, "apply", "second", "policy", "reject.json", "--vora", exe)
    assert json.loads((folder / "second").read_bytes())["approvals"]["approved"]["status"] == "rejected"
    run(*job, "--resume", "second", code=1)
    print("Signed quorum, failure preservation, replay rejection and resume passed")
