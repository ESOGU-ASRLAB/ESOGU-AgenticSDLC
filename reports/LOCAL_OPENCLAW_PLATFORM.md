# Local OpenClaw platform

## Workstation audit

The observed host is `matisse`, a Casper Excalibur Gaming E650 workstation with Ubuntu 22.04.5 LTS, kernel 6.8.0-149, RTX 4060 with 8,188 MiB VRAM and NVIDIA driver 580.178.04. No separate lab deployment target was identified or contacted. SSH and RustDesk are active and boot-enabled. SSH has existing wildcard listeners on TCP 22. This work left their configuration and access paths in place.

| Component | Verified on this workstation |
| --- | --- |
| Ollama 0.40.19 | Boot-enabled, loopback TCP 11434, cloud disabled, one parallel request and one loaded model allowed |
| Local models | All three requested tags and their digests are present. Ollama advertises tools for each |
| OpenClaw 2026.11.13 | Existing token-authenticated inference Gateway remains on loopback TCP 18789. Installed Node.js 24.23.0 and npm 11.21.3 |
| Rootless Docker 29.10.1 | Rootless and seccomp verified. Existing pinned sandbox image available locally |
| Boot persistence | Ollama is enabled and user linger is on. OpenClaw and Docker were running from transient user units |
| Storage | About 15.62 GiB internal free during the audit. The external WD volume UUID `F01A12D61A1299A4` is mounted at `/media/matisse/New Volume` with NTFS3 and about 931.19 GiB free |

The estimated internal headroom is about 630 MiB. Small profile and sandbox checks fit. Check actual incremental build, cache and dataset requirements before heavier additions. The earlier archival proposal is an evidence backup and would reclaim little space even if later authorized. For sustained local projects, provision additional Linux storage on the confirmed host before enabling large dependencies or image builds. Existing model weights, databases and archives were left in place. [Storage inventory](STORAGE_AUDIT.md)

## Controller and agent integration

A project-scoped native profile registers the Orchestrator, Requirements Engineer, Software Architect, Developer, QA Engineer, Security Reviewer, DevOps Engineer and Documentation Agent through the installed OpenClaw CLI. The installed CLI verified each role's effective sandbox policy. Each project keeps distinct role workspaces, agent state and handoff records. Existing local Ollama models are selectable in the profile, with Nemotron pinned as the trial default, no cloud fallback and one active agent turn. Tool validation is a separate gate from model capability metadata. [Native profile implementation](../orchestrator/native_profile.py) · [Existing role contracts](../contracts/roles.json)

Source editing and reviewed execution use separate OpenClaw sessions. The editing profile grants role-specific read and write tools. The test profile mounts the reviewed source read-only and uses sandbox-only exec with elevated access disabled. The sandbox uses the digest-pinned image, disabled networking, read-only root, dropped capabilities and limits of two CPUs, 1 GiB RAM and 256 PIDs. No credential directories, Docker socket, other projects or controller database are mounted for the agent. Security role work is confined to defensive review of supplied local artifacts. [Installed functionality reference](https://docs.openclaw.ai/gateway/sandboxing)

The intake entrypoint uses the existing ASRLab controller, schema and prerequisite stages with separate platform state. It accepts a bounded brief or a byte-limited allowlisted snapshot of source files. The input digest is stored before agent work. A deterministic fixture verified that an uncertain job blocks a new claim, survives reopening the database and can resume only after reconciliation records that the prior work ended. The complete arbitrary-project stage worker, cancellation of verified running turns, automatic project promotion and sustained service operation still require implementation and acceptance.

| Stage | Controller-owned handoff |
| --- | --- |
| Intake and planning | Project ID, brief and immutable import manifest |
| Requirements and architecture | Numbered requirements, independent acceptance predicates and architecture digest reviewed by the operator |
| Implementation | Exact approved architecture, reviewed repository snapshot and task budget |
| QA and defensive review | Immutable candidate digest, independently maintained tests and scoped local findings |
| Packaging and documentation | Candidate, verified package, local run instructions and exact verification receipts |
| Release | Exact package and evidence manifest for separate human approval |

[Platform intake](../orchestrator/native_platform.py) · [Existing controller](../orchestrator/controller.py)

## Native Developer acceptance

The disposable duration utility used the installed OpenClaw embedded agent and the exact pinned Nemotron. Codex provided the project brief, test fixtures, orchestration and review. Nemotron authored the application function.

| Acceptance step | Result |
| --- | --- |
| Read an existing project file | Native `read` succeeded against `README.md` |
| Create source using the native file tool | `duration.py` persisted, but OpenClaw reported failed write verification and the turn timed out |
| Review and run a test in the sandbox | Reviewed source SHA-256 `feaa72be482e9412716b5af1952a874867977dc0e4a7b801be2b20dc8086815b`. Native `exec` ran the actual test with source mounted read-only |
| Read a genuine failure | The duration behavior passed and the deliberately mismatched README heading failed. Nemotron correctly named the failing assertion |
| Repair an existing file | Native `edit` corrected the README heading, with the Python source hash unchanged |
| Independent test | Both assertions passed inside the pinned rootless sandbox |
| Full native tool qualification | Failed at native creation verification. The cross-role SDLC acceptance remains unrun |

The failed creation produced a mode-0600 file with host UID/GID 100999. The host-side verification path raised `EACCES`. The reviewed bytes could be retrieved through the same nonroot sandbox identity. This establishes a workspace ownership mismatch on this rootless setup. A separate test attempt was rejected during sandbox provisioning because agent-scoped reuse encountered different read-write and read-only mounts. A distinct per-session read-only sandbox resolved the provisioning issue without recreating the existing edit sandbox.

Four controller attempts were recorded, with three native agent turns reaching Ollama and one rejected before dispatch. Nemotron was unloaded after the trial. The next runtime acceptance should verify a supported file-tool ownership configuration that lets OpenClaw check new files while preserving the nonroot sandbox, mount policy and disabled network. Once creation verifies successfully, run the ordered eight-role exercise against the same small project before enabling a persistent worker. [Trial outcomes](../state/native_openclaw/duration-pilot/evidence/VERIFICATION.json) · [Rootless test transcript](../state/native_openclaw/duration-pilot/evidence/INDEPENDENT.log) · [Observed native test failure](../state/native_openclaw/duration-pilot/evidence/03-observe/native-exec-result.json) · [Native tool runner](../orchestrator/native_trial.py)

## Persistence and application publication

The checked-in Docker and Gateway user-unit definitions use the installed binaries, existing state, same socket and same loopback Gateway. They passed `systemd-analyze --user verify`. Migrating from the current transient unit names would interrupt those two services. The definitions are staged for an explicitly authorized maintenance window. Boot, controlled restart and a 24-hour endurance run remain separate evidence gates. An endurance run should retain resource minima, ordered terminal receipts, orphaned work counts, and checks for safe pause and reconciliation. [Rootless Docker unit](../configs/systemd/asrlab-docker-rootless.service) · [Gateway unit](../configs/systemd/asrlab-openclaw-phase04.service)

The preserved pilot transcript showed `HostConfig.PortBindings` requesting loopback publication and `NetworkSettings.Ports` reporting a null active mapping on the isolated internal bridge. This affects host access to that application topology. Native command run and verification sandboxes use `network=none` and need no host publication. The management UI and any future isolated application publication should have separate verification of their approved topology. Direct rootless container IP access from the host crosses a namespace boundary, and external isolation on an internal bridge is intentional. [Observed runtime evidence](../state/reference_implementation/execution-1/offline-runtime-04.log) · [Docker internal networks](https://docs.docker.com/reference/cli/docker/network/create/#network-internal-mode---internal) · [Docker rootless networking](https://docs.docker.com/engine/security/rootless/troubleshoot/#ipaddress-shown-in-docker-inspect-is-unreachable)

## Management and Virtual Office decision

After the core native tool gate passes, serve the management UI on loopback through a controlled controller API. Use controller operations for project creation/import, scoped task submission, role and model selection, pause and cancellation, exact-hash approvals, and execution history. Use read-only endpoints for resource samples, bounded logs and digest-bound artifacts. State and tool activity can stream over one authenticated local event channel. The eight avatars should consume observed state transitions for idle, working, paused, blocked and failed states. Missing telemetry should display as unknown. Keep the view separate from the worker.

| Candidate | Assessment |
| --- | --- |
| Star Office UI | Its existing OpenClaw status integration and multi-agent layout best fit a read-only office. Its backend declares Flask and Pillow. The code is MIT and the included artwork has separate noncommercial terms. Reuse a small view or state mapping with reviewed artwork rights and an entirely local event feed. Omit remote joins, upload and image generation, and leave secrets and memory files outside the view. |
| Pixel Agents | The package is MIT and has VS Code extension, server and webview components. Its documented extension centers on Claude Code, so independent OpenClaw use needs a replacement event adapter. Review bundled art and attribution separately. Prefer this as a renderer reference if Star Office UI component reuse is unsuitable. |
| Phaser | The MIT Canvas/WebGL engine can run bundled locally. It requires an original office layout, separately licensed assets and a controller event adapter. Reserve it for a custom office when simpler component reuse is unsuitable. |

No visualization dependency was installed. Exact upstream revisions, distributable asset rights and offline package sizes need verification before adoption. [Star Office UI source and requirements](https://github.com/ringhyacinth/Star-Office-UI) · [Star Office UI license](https://raw.githubusercontent.com/ringhyacinth/Star-Office-UI/master/LICENSE) · [Pixel Agents manifest](https://raw.githubusercontent.com/pixel-agents-hq/pixel-agents/main/package.json) · [Phaser source and license](https://github.com/phaserjs/phaser)
