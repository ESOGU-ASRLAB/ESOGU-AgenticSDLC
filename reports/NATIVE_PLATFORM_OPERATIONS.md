# Native platform operations

## Acceptance boundaries

The disposable Developer ownership trial established native file creation, reading, editing and sandbox test execution. Its original independent behavioral result remains failed. The separately authorized final repair used a fresh disposable edit-only session and passed the unchanged duration tests. That success applies to the final duration candidate. Each new project still requires its own independent acceptance, and full eight-role live acceptance is tracked independently.

The new platform worker uses the existing controller database, audit events, checkpoint records and host-wide operator lock. It stages immutable project briefs and allowlisted text imports, invokes one local OpenClaw role at a time, and verifies the effective model and native tool receipt. Requirements, architecture, Developer verification, QA, defensive review, packaging and release have explicit digest-bound human gates. A rejected safety verdict stalls the queue. Pause prevents new dispatch, cancellation lets an in-flight turn stop without promotion, and an unresolved interruption blocks new work until reconciled. An interrupted stage can resume only with recorded stop evidence and an unused attempt.

The general workflow uses nonroot, read-only project-snapshot sessions. The Developer uses native reads and submits repository files as structured proposals for controller staging. The mapped writer from the duration trial is scoped to that disposable session. The worker currently accepts small UTF-8 repositories and an operator-supplied Python unittest module for independent execution. The operator reviews the exact source first. The sandbox protects the host and mounts the candidate and test bytes read-only. Review remains important because Python tests can share an interpreter with the reviewed module.

## Local dashboard

Launch manually during an approved local test window.

```bash
python3 -B -m orchestrator.native_dashboard
```

Open the dashboard at loopback port 19001. The dashboard creates its local key in `state/native_openclaw/dashboard.key` with mode 0600. Supply that key in the dashboard's access field. Keep the key outside tickets and execution records. The browser can submit a brief, optionally import from an explicitly staged subdirectory of `state/native_openclaw/imports`, select a local model, submit or control the queue, inspect bounded execution history, preview immutable artifacts, and authorize an exact handoff. Release review approves the local release candidate only.

To run the worker independently of a dashboard session, start `python3 -B -m orchestrator.native_worker serve`. It polls the same local database and logs execution edges. Use `serve --once` for one eligible stage. Before Developer approval, an operator can review the artifact through the dashboard and run the independent test module.

```bash
python3 -B -m orchestrator.native_worker verify PROJECT CANDIDATE_SHA256 /path/to/operator_tests.py --reviewer REVIEWER
```

Enter the resulting passing verification SHA-256 in the Developer review alongside the candidate digest. Test source and a pinned sandbox receipt are kept outside all agent workspaces.

## Star Office UI activity

The dashboard publishes the Star Office UI read-side `GET /status` and `GET /agents` contracts. Their data comes from real controller stage state and currently observed local model residency. Eight records represent the eight roles. Unknown telemetry remains unknown in the bundled office view. The feed contains fixed role names and bounded operating labels, with no prompts or evidence file contents. The adapter leaves out visitor mutations, demo activity, external channels and image-generation routes.

A separately reviewed local copy of the upstream renderer can consume these two endpoints on the same loopback origin. That renderer and its artwork have not been installed. The current dashboard has an animated status view using local CSS and JavaScript without external dependencies. Upstream code uses MIT terms and its artwork has separate rights restrictions. [Upstream frontend](https://github.com/ringhyacinth/Star-Office-UI/blob/master/frontend/index.html) · [Upstream license](https://github.com/ringhyacinth/Star-Office-UI/blob/master/LICENSE)

## Staged persistence and maintenance

The staged worker and dashboard user units use the installed Python entrypoints. The worker is ordered after the staged rootless Docker unit. Ollama is reached on loopback. The live Gateway remains a separate inference service. The staged unit files passed `systemd-analyze --user verify`.

A maintenance window should identify the active transient Docker and Gateway units, record socket and service state, drain work and verify no in-flight or unreconciled job. Back up the affected user-unit definitions to a designated local evidence location. Stop the transient units before enabling their persistent counterparts to avoid competing for socket and port ownership. Start and verify the rootless Docker and Gateway units first, then the worker and loopback dashboard. On failure, stop the newly enabled units and restore the recorded transient service commands and definitions. Verify loopback endpoints, unchanged SSH and RustDesk availability, and the preserved SQLite queue before leaving the maintenance window.

Service migration, user-unit activation, reboot testing and the 24-hour endurance run remain pending authorization. [Worker unit](../configs/systemd/asrlab-native-worker.service) · [Dashboard unit](../configs/systemd/asrlab-native-dashboard.service)

## Verified run on 3 December 2026

The duration utility entered the live workflow with intake SHA-256 `53c3b6769d4ddce0029900eed29f33af103c27721d02b8f7bf6e307448c37d4e`. The first Orchestrator attempt timed out because its nonroot sandbox could not traverse the private `/workspace` directory. The controller preserved the timed-out attempt, verified that the CLI and Ollama request had ended, stopped the exact sandbox and spent the remaining stage attempt. That retry successfully read the brief and prior handoff through native OpenClaw with the reviewed mounts and isolation intact. Nemotron returned prose despite the then-current JSON contract. The controller rejected the response and closed the project run at Orchestrator. Requirements through release did not run.

Following closure, planning and documentation stages were changed to accept bounded Markdown. Developer source proposals and QA, security and DevOps verdicts retain structured validation. This change is forward-only. The failed stage and the full eight-role acceptance result were preserved.

Deterministic verification covered all eight installed OpenClaw profiles, digest-bound stage sequencing and release review, missing evidence, cancellation, unknown telemetry and restart reconciliation. The dashboard and Star Office feed passed the authenticated loopback HTTP check. The installed Chrome browser rendered eight role cards against live state with exactly one active role during native execution. This verifies the activity view and integration feed. The upstream Star Office UI renderer remains outside the installed stack.

[Live SDLC closure](../state/native_openclaw/duration-sdlc-01/CLOSURE.json) · [First attempt reconciliation](../state/native_openclaw/duration-sdlc-01/turns/main/1/reconciliation.json) · [Second attempt native receipt](../state/native_openclaw/duration-sdlc-01/turns/main/2/response.json) · [Second attempt sandbox checks](../state/native_openclaw/duration-sdlc-01/turns/main/2/sandbox.json)
