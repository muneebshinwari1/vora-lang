# Getting help with Vora

Start with the [manual](docs/README.md). Use `vora --help` to confirm the version.
If you built from source, use the binary in `native/dist`. Commands that use
`native/examples` are relative to a source checkout. Installed examples live
under `share/vora/examples` inside the extracted package.

| Symptom | What to check |
| --- | --- |
| Connection refused | Run with `--provider demo` to isolate the workflow. For inference, check the model alias, server port and loopback endpoint in the [native guide](native/README.md). |
| Exit code 2 | The workflow paused. Run `vora approvals CHECKPOINT.json`, review the exact output and follow the [decision steps](docs/human-approval.md). |
| Resume rejects a checkpoint | Match the original workflow, input, model and settings. Follow the [recovery guide](docs/compatibility.md) before starting a new job. |
| Installer refuses an existing directory | Choose a new, unused path. Keep the previous installation and state until verification succeeds. |

Search [existing issues](https://github.com/muneebshinwari1/vora-lang/issues)
before [opening a report](https://github.com/muneebshinwari1/vora-lang/issues/new/choose).
Include the OS and architecture, version, installation method, smallest reproducible
example and sanitized error. Never attach private state, keys or tokens.
Use [private reporting](SECURITY.md) for suspected vulnerabilities.
