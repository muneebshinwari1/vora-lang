# Vora roadmap

Vora 0.5.0 is the current stable native release. These priorities are not delivery dates or compatibility guarantees.

## Implemented on the 0.4 development line

- Windows, Linux and macOS local HTTP providers.
- CMake installation and engine packages.
- Bounded agent memory, checkpoint/resume and controlled tool steps.

## Released in 0.5.0

- Conditional agent calls on structurally validated keep/revise verdicts.
- Bounded writer–critic loops, shared budgets and durable completed-stage recovery.
- Parallel branch/join examples, graph traces and crash/failure regressions.
- Durable local human approvals with explicit decisions and restart recovery.
- Offline HTML trace inspection with search/event filters.
- Optional signed decisions and OIDC executor authentication.

## Next priorities

1. Make fresh-clone local-model setup easier, with explicit downloads and hash verification.
2. Improve diagnostics and examples for first-time authors and contributors.
3. Evaluate model quality and authoring effort against reproducible baselines.
4. Keep archived checkpoint and installer tests current across supported platforms.
5. Evaluate authenticated review services and a live approval inbox as separate future work.

## Contribution ideas

- Reproduce a fresh Linux/macOS build and improve the instructions.
- Add an example combining JSON selection with deterministic validation.
- Improve an error message with a focused regression case.
- Report confusing quickstart steps with OS, compiler and exact command.

Check [open issues](https://github.com/muneebshinwari1/vora-lang/issues) before starting. Discuss grammar and capability changes first; see [CONTRIBUTING.md](CONTRIBUTING.md).
