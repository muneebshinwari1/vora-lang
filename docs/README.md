# Vora 0.5 manual

[Install and verify Vora](installation.md) or [build from source](../README.md).
For the following commands, open the extracted release directory containing
`bin` and `share`. In PowerShell replace `./bin/vora` with `.\bin\vora.exe`.

## First workflow without a model

```sh
./bin/vora check share/vora/examples/quickstart-fast.vora
./bin/vora plan share/vora/examples/quickstart-fast.vora
./bin/vora run share/vora/examples/quickstart-fast.vora --provider demo --input "Welcome a new contributor"
```

The first command validates the workflow. The plan shows which steps depend on
each other. The last command simulates responses from a writer, critic and editor.
For real inference, configure a [local server](../native/docs/model-setup.md)
and remove `--provider demo`. Model weights are separate downloads.

## Find the right guide

| Task | Guide |
| --- | --- |
| Write a workflow and understand CLI options | [Native guide](../native/README.md) and [language specification](../SPEC.md) |
| Run independent steps, route results or limit review rounds | [Agent graphs and offline trace viewer](agent-graphs.md) |
| Grant a workflow access to specific files | [Tool schemas and workspace rules](../native/docs/tools.md) |
| Pause, inspect, approve or reject a draft | [Human approval walkthrough](human-approval.md) |
| Verify multiple signatures or enable optional executor login | [Signed approvals and OIDC](signed-approvals.md) |
| Upgrade, restore state or roll back | [Compatibility](compatibility.md) and [operations](production-readiness.md) |
| Get help or report a problem | [Support](../SUPPORT.md) and [security](../SECURITY.md) |
| Contribute a change | [Contributor guide](../CONTRIBUTING.md), [governance](../GOVERNANCE.md) and [roadmap](../ROADMAP.md) |

## Release evidence

The [0.5.0 release](https://github.com/muneebshinwari1/vora-lang/releases/tag/v0.5.0)
includes four archives, checksums, a manifest and a load report.
[Release CI](https://github.com/muneebshinwari1/vora-lang/actions/runs/49871586397)
covers Windows x64, Linux x64 and both Mac architectures. The release candidate
completed 84 sequential local-model workflows in 915 seconds with zero failures
and a 24.94-second p95. A previous interrupted trial recorded one timeout.
These measurements describe one Windows machine and workload.

Earlier [graph tests](graphs-0.5-validation.md), [approval tests](human-approval-validation.md),
[November validation](local-validation-2026-11.md) and [development load tests](windows-soak-2026-12.md)
describe specific earlier builds. The [hosted approval design](authenticated-approval-design.md)
is a proposal. The [Python prototype](../PYTHON_PROTOTYPE.md) has its own syntax and limitations.
