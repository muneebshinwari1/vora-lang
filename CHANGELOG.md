# Changelog

## 0.5.0

- Add a reproducible Docker sanitizer build stage and Debian-compatible safe
  archive verification; record Linux packaging and scoped agent review evidence.
- Add native human approval gates with durable pending/approved/rejected state,
  exact output snapshots, unique request IDs, operator labels/reasons and explicit resume.
- Add approvals/decide CLI commands, terminal rejection, version-2 approval checkpoints,
  batch-boundary pause, zero-call release and process-restart/lock/write-failure tests.

- Add a self-contained offline HTML trace inspector with search, event/failure filters,
  bounded input, escaped text rendering and exclusive output creation.

- Add conditional agent calls using validated critique verdicts and exact fallback outputs.
- Add writer–critic loops capped at 1..10 rounds; keep releases output, exhaustion fails.
- Save completed loop stages for resume while retaining every call reservation.
- Extend plans, checkpoint identity and timed traces for routing/review execution.
- Retain bounded parallel DAG scheduling and test overlapping reviewed branches/joins.
- Add graph examples, native/HTTP fixtures and graph deployment/migration documentation.
- Support a separate native binary output directory for isolated development builds.
- Add optional signed approvals and OIDC executor login to the source tools.
- Verify Intel and Apple Silicon Mac packages alongside Windows and Linux x64.

## 0.4.0 - 2026-10-03

- Write and flush one Windows handle; recover brief target-reader locks and report checkpoint storage failures.
- Freeze the native 0.4 patch compatibility contract and document preview migration/rollback.
- Verify archived checkpoint compatibility and clean archive installation in CI.
- Add a reproducible real-model soak harness with call/result and sampled RSS metrics.
- Package the deployment runbook and compatibility contract with the engine.
- Correct timeout fixture accounting: reserved attempts can expire before transmission.

## 0.4.0-dev — development previews

- Enforce prompt and tool-field limits before interpolation appends, including
  memory and repair context; add guarded allocation regression coverage.
- Bound workflow/input reads, source lines/statements, calls and expanded prompts.
- Reject deeply nested state/model JSON and oversized embedded-provider results.
- Atomically save result/trace JSON and reject collisions with source/input/state.
- Flush state files to storage and sync Unix parent directories before returning.
- Add configurable local HTTP attempt timeouts, bound into checkpoint identity.
- Register CLI fixtures with CTest and add an ASan/UBSan CI job.
- Add failure regressions and 200 repeated graph runs to the native test suite.
- Document production deployment scope, recovery and outstanding release gates.

- Add a multi-stage non-root Docker image and tested amd64/arm64 GHCR publication.
- Add checksum-pinned Scoop/Homebrew manifests and a direct Unix installer.
- Add installation, model networking, update and uninstall documentation.

- Add Linux/macOS libcurl HTTP support alongside Windows WinHTTP.
- Add CMake installation and ZIP/TGZ engine packages.
- Add bounded opt-in agent memory and configuration-bound checkpoint/resume.
- Add five capability-controlled builtins and tool-only workflows.
- Add native state/tools and HTTP/CLI regression coverage across three platforms.
- Align native-first documentation, contributor instructions and security scope.
- Publish tested CI package artifacts and document preview releases.


## 0.3.0 — 2026-09-09

- Add native `require STEP sentences N` validation.
- Add exact, case-sensitive `require STEP contains "text"` validation.
- Add exact, case-sensitive `forbid STEP contains "text"` validation.
- Add bounded `repair STEP max N` model repair calls.
- Record repair attempts and failed-check counts without response content in traces.
- Keep repair attempts separate from transient transport retries while sharing the
  global provider-call limit.
- Add parser/runtime regression coverage and a runnable guarded-notice example.

## 0.2.0 — 2026-09-08

- Add the native C++17 workflow engine and local llama.cpp provider.
- Add structured critique validation, call limits, retries, traces, and local
  Windows launchers.
- Add fixed model-quality evaluation fixtures and independent grading.
