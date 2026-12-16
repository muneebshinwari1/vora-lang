# Windows sustained load, 2026-12-16

Tested the Release build from signed approvals commit 4361a4e using
native/quickstart-fast.vora, llama.cpp b10859 and Qwen3-0.6B-Q8_0 on loopback.
Executable SHA-256 was F5A645E6E19D68B846C380EE71EA4E124D57221FD52464EE029BFB68E401C73F.

The 900-second test finished in 900.582 seconds. All 298 sequential jobs
completed with three calls each (894 total), three saved outputs, a workflow
completion trace and a nonempty result. There were zero failed jobs.
Nearest-rank p95 was 3.82 seconds. Maximum sampled engine RSS was 10,862,592
bytes at 50 ms sampling intervals. Model server RSS was 1,178,312,704 bytes
at start and 716,267,520 at finish. These two samples do not measure its peak.

Reproduce from the repository root with the pinned local server already running
and a new private output directory. Install psutil for the test harness.

```sh
python native/tests/soak.py --exe native/dist/vora.exe --workflow native/quickstart-fast.vora --output-dir PRIVATE_NEW_DIRECTORY --seconds 900 --concurrency 1 --http-timeout-ms 120000
```

This measures a fresh CLI process per job on one Windows host. It excludes
concurrent jobs, operator login, human review time, factual quality and hosted
service capacity. Keep the one-job limit for this hardware profile.
