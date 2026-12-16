# Signed approvals for local workflows

Use the optional Python helper with a trusted executor and a source build of
Vora that supports `decide --expect-state`. The native runtime still runs
without Python. Install the helper dependency in a private virtual environment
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
