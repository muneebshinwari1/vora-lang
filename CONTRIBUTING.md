# Contributing to Vora

Vora is an agent-workflow language with a native C++ engine and an
older Python reference prototype. Small, focused pull requests are welcome.

By participating, you agree to follow the [Code of Conduct](CODE_OF_CONDUCT.md).

## Good ways to contribute

- Reproduce and fix a parser or runtime bug.
- Add a focused validator with clear, deterministic semantics.
- Improve Windows/Linux/macOS builds, local-model setup, examples, or documentation.
- Add meaningful tests for concurrency, failure handling, and output contracts.
- Improve evaluation methodology without deleting or hiding failed results.

For a first contribution, look for issues labeled `good first issue` or
`help wanted`. If none fits, open a feature request describing the concrete
workflow that is difficult to express today.

## Development workflow

1. Fork the repository and create a branch from `main`.
2. Keep one pull request focused on one problem.
3. Add tests that fail before the change and pass after it when practical.
4. Run the relevant checks below.
5. Open a pull request using the repository template and respond to review.

For grammar or runtime changes, open an issue first. State the proposed syntax,
execution semantics, failure behavior, compatibility impact, and an example.

## Before opening a pull request

1. Describe the behavior change and its limits.
2. Add or update a meaningful regression test when behavior changes.
3. Run the checks for the component you changed.
4. Do not commit model weights, generated binaries, execution outputs, logs,
   credentials, or machine-specific state.

### Native engine

On Windows with Visual Studio 2022 C++ Build Tools and CMake:

```powershell
./native/build.ps1
```

On Linux/macOS with CMake, a C++17 compiler and libcurl development files:

```sh
cmake -S native -B native/build -DCMAKE_BUILD_TYPE=Release
cmake --build native/build --parallel 2
ctest --test-dir native/build --output-on-failure
```

Ubuntu needs `build-essential cmake libcurl4-openssl-dev`; macOS needs Xcode
command-line tools and CMake. For distribution changes, test installation into
a temporary prefix and run `cpack -C Release` from `native/build`. See the
[release procedure](docs/releases.md).

Install Python before configuring CMake to include all five CLI suites
(HTTP, state, tools, graphs and approvals). CTest then lists 13 groups with
`ctest --test-dir native/build -C Release -N`. Without Python, eight native
groups run. Windows build.ps1 already runs CTest.

### Optional approval helpers

In a Python 3.10+ virtual environment, run the following from the repository
root. On Windows use `native/dist/vora.exe` as the last argument.

```sh
python -m pip install -r scripts/requirements-oidc.txt
python scripts/test_approval_oidc.py
python scripts/test_approval_receipts.py native/dist/vora
```

These tests use local fixtures and disposable keys. Never include a real
token, private key or checkpoint in a pull request.

### Python prototype

```powershell
python -m unittest discover -s tests -v
```

## Claims and evidence

Keep engineering, model-quality, and product claims separate. A successful
workflow execution proves data flow, not factual correctness. Preserve failed
evaluation runs and document model, prompt, fixture, and executable hashes when
reporting comparisons.

## Review and licensing

Maintainers review contributions for scope, correctness, compatibility,
security, tests, and documentation. CI must pass before merge. Contributions
are accepted under the repository's [MIT License](LICENSE). Do not submit code
you do not have the right to license.
