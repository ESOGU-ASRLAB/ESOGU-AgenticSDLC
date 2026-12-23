# Architecture

## What was deployed

```
Windows host (all listeners on 127.0.0.1)
├── ASRLab services, untouched: Ollama 11434 · OpenClaw 18789 · dashboard 19001
├── Evaluation Ollama 11435     same model files, 64K context, cloud disabled
├── Isolated dashboard 19101    copy of the source, own key and database, read-only
└── Docker Desktop
    ├── noca-eval-relay         the only container with a route out; forwards 11435 and 19101
    └── internal network, no internet
        ├── noca-eval-desktop   Xfce/X11 + Chromium + signed NOCA controllers (8000/8001/8002, TLS + token)
        └── NOCA agent          planner → executor → assessor, one container per command
```

NOCA is outside the platform it tests. It reaches ASRLab Studio only through the browser, as a user would. OpenClaw, the SDLC controller and the specialist agents are not replaced or modified.

## How this differs from the requested architecture

| Requested | Deployed | Reason |
|---|---|---|
| OpenShell sandbox | Docker container on an internal network | OpenShell is started by the NOCA CLI, which on Windows needs an Ubuntu WSL2 distribution. That is a system change awaiting approval. |
| Signed agent image | Agent built from source at the signed image's commit | `ghcr.io` was unreachable from this network. The image signature was verified; its layers could not be downloaded. |
| Full AgenticSDLC behind the Studio | Read-only dashboard | The SDLC worker needs Ubuntu. |

The internal network gives the same practical guarantee for one property only: no internet access. It does not provide OpenShell's filesystem policy, credential router or syscall rules, so nothing here is evidence about OpenShell.

## Trust boundaries checked

| Boundary | Result |
|---|---|
| Target to internet, by name and by IP | blocked |
| Target to live Ollama 11434 and OpenClaw 18789 | blocked |
| Controller without token / wrong token / untrusted certificate | 401 / 403 / TLS failure |
| Dashboard changes, live and isolated | 405 on all seven endpoints |

## ASRLab Studio in brief

A Python standard-library dashboard (`orchestrator/native_dashboard.py`) serves a plain JavaScript UI with Workspace, Chat and Endurance Monitor sections. On Ubuntu, `native_worker.py` runs eight roles in sequence through OpenClaw, with SQLite state, SHA-256 handoffs, frozen QA tests, sandboxed verification and human approval gates.
