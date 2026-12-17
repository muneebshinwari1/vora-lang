# Native 0.5 compatibility and migration from 0.4

This contract covers native 0.5.x. The Python prototype has a separate interface.
The grammar is defined in [SPEC.md](../SPEC.md). The public CLI includes
`check`, `plan`, `run`, `approvals` and `decide`.
Patch releases preserve valid reviewed 0.5.0 workflows, flags,
JSON result fields and version-1 memory/checkpoint semantics. Security fixes may
reject unsafe inputs previously accepted; release notes must identify these.
New minor versions may break compatibility only with migration/rollback notes.
Trace event ordering across independent workers is not a stable ordering promise.

## State and upgrades

Memory format vora-memory version 1 is supported. Checkpoint format
vora-checkpoint version 1 requires the full configuration identity, including
http_timeout_ms and tool_api. Resume validates workflow, input, provider, model,
generation configuration, budgets, tool grants/workspace and memory mode.
Changing any of these requires a new job. Do not rewrite identity to bypass checks.
Unsupported versions are rejected; no automatic lossy conversion is provided.
The archived checkpoint regression relocates only a test workspace placeholder;
this is fixture setup, not a production state migration procedure.

Earlier 0.4.0-dev.1 checkpoints without http_timeout_ms are intentionally
incompatible. Keep their backup, finish them with their original pinned binary,
or start a new job with the new binary. Their completed responses can be retained
as ordinary job records; do not copy calls/results into a new checkpoint.
Role-scoped version-1 memory is retained if its schema and roles remain valid.
Back up memory and checkpoints before upgrading; new jobs use distinct paths.

## Rollback

Keep the old binary/package, model configuration and untouched state backups.
Stop the job supervisor and confirm active writers exited. Switch the pinned
binary to the previous version and restore only its own compatible state copy.
Do not overwrite an in-flight writer or edit a persisted call budget. Check the
workflow with the selected version, then resume only a matching checkpoint.
Atomic write does not imply exactly-once model calls or power-loss guarantees.

## Native 0.5 patch contract

Plain 0.4 workflow identities and version-1 archived fixtures are retained.
Conditional syntax and review directives require the native 0.5 engine.
Their identity includes routing and round limits; reviewed outputs require
consistent graph-stage checkpoint state. See [agent graphs](agent-graphs.md).
0.4 cannot parse these workflows. Preserve the matching binary and
backups for recovery; do not copy loop state into a 0.4 job or edit its identity.
0.5.x patches preserve the documented graph grammar, CLI and checkpoint formats subject to the security exceptions above.

Workflows containing human approval gates use checkpoint version 2, with approval
records bound to saved source values and gate identity. Plain 0.4/0.5 workflows
continue to use version 1. Version 2 requires 0.5. Retain matching binaries
and backups and do not downgrade/rewrite its records. See [human approval](human-approval.md).
