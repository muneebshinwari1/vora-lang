# Signed approvals for local workflows

Use the optional Python helper with a trusted executor and a Vora 0.5 binary
that supports `decide --expect-state`. The native runtime still runs
without Python. Run these commands from the matching source checkout. Install the helper dependency in a private virtual environment
with `python -m pip install "cryptography>=42"` (Python 3.10+).

The executor controls the checkpoint, executable, helper and policy. Reviewers
receive a private copy of the paused checkpoint, which can include plaintext
prompts, memory and outputs. Share it only with authorized reviewers. Keep the
policy outside the workflow workspace and verify each key owner separately.
Each reviewer keeps their own OpenSSH Ed25519 private key. Never send private
keys to the executor. A passphrase prompt is supported.

Create a policy file using the actual contents of the reviewers' public keys.

```json
{"threshold":2,"keys":{"alice":"ssh-ed25519 REPLACE_ALICE","bob":"ssh-ed25519 REPLACE_BOB"}}
```

Use 1 to 5 distinct public keys with names of 1 to 24 ASCII letters, digits
or underscores. The threshold applies equally to approval and rejection.
Review the workflow and exact candidate with `vora approvals state.json`.
Each reviewer signs the same pending checkpoint, step, action and reason on
their own machine. These examples assume the human-approval example workflow.

```sh
python scripts/approval_receipts.py sign state.json approved approve "Reviewed draft" alice ~/.ssh/alice alice.json
python scripts/approval_receipts.py sign state.json approved approve "Reviewed draft" bob ~/.ssh/bob bob.json
```

The executor collects the receipt files and runs the following commands.
Replace the executable path with the trusted build location.

```sh
python scripts/approval_receipts.py verify state.json policy.json alice.json bob.json
python scripts/approval_receipts.py apply state.json policy.json alice.json bob.json --vora ./native/dist/vora
```

Check the exit status. Verification alone does not save a decision. Apply
verifies again and compares the exact checkpoint bytes under the native writer
lock. Resume separately with the original workflow and options. A rejection
is terminal. Use fresh signatures after any state change, including another
gate's decision. For later verification retain the pre-decision checkpoint,
receipts and policy in private storage. Signatures cover the signer name,
request, transaction, step, action, reason and a SHA-256 digest of the entire
checkpoint serialized by this tool.

## Trust limits

The tool authenticates possession of enrolled keys. Separate keys can belong
to one person. Direct native decisions remain available to local writers.
Restrict checkpoint writes and executor access to enforce this process.
The native operator label alone is never proof of a signature. Restoring a
previous pending snapshot permits reuse of matching receipts. There is no
external replay ledger, expiry, OIDC login or hosted authorization service.
Use trusted local files and protect temporary storage. No network is needed
for signing or verification after installing dependencies.
## Require an OIDC login for the executor

Install the optional dependencies in the helper's virtual environment with
`python -m pip install -r scripts/requirements-oidc.txt`. Register a native
public client for authorization code with S256 PKCE, without a client secret.
Register exactly `http://127.0.0.1:18642/callback`. The issuer must provide
HTTPS discovery, authorization, token and JWKS endpoints, plus RS256 ID tokens
with a key ID and a single audience. Use the issuer's exact URL.

Add this property to the trusted policy alongside keys and threshold.

```json
{
  "oidc": {
    "issuer": "https://id.example.org/tenant",
    "client_id": "registered-public-client-id",
    "subjects": ["approved-operator-subject"]
  }
}
```

Replace every example value. Restrict policy writes to administrators and keep
one policy per workflow scope. Use stable subject identifiers from the issuer.
An empty or invalid OIDC block fails closed. Omitting the entire property keeps
offline operation. The executor must control which policy file is used.

After signature verification, apply opens the system browser for a fresh code
exchange. Existing provider sessions may allow single sign-on. The helper checks
state, nonce, issuer, audience, signature, token times and the subject allowlist.
It uses one local callback and waits up to 120 seconds. No client secret is
needed. No tokens are written to the receipts or checkpoint. The operator label
contains a SHA-256 digest of the JSON issuer/subject pair and a shortened hash
of the sorted signer list. Retain receipts for signer attribution.

This authenticates the person running apply, independently of the signing keys.
It does not prove each remote signer logged in. Verify only checks signatures.
A trusted executor must restrict access to raw decide, checkpoints and policy.
The separate hosted approval service and replay ledger in the design document
remain future work. Run `python scripts/test_approval_oidc.py` for synthetic
protocol tests. Verify a real allowed and denied account before deployment.

## Executor login validation

Local testing on Windows used a disposable Dex v2.42.0 Docker container,
in-memory storage, a temporary TLS certificate trusted only by the test process
and a generated test account. An automated form client followed the real
authorization redirect to the loopback listener. Discovery, code exchange,
S256 PKCE, RS256 verification against Dex JWKS and the allowed subject passed.
A second login with a mismatched allowlist was denied. The container and
temporary credentials were removed. No company tenant was used. This exercise
covered the login function separately from native signed-decision tests.
