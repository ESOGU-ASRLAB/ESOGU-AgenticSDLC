# Phase 05 Docker Engine installation

**PASS.** Docker Engine and CLI 29.10.1 connected over the private rootless UNIX socket. The official hello-world image exited 0 with container networking disabled. Live containers independently confirmed CPU, memory, and PID limits. [Installation log](../logs/phase-05-docker-installation.log) · [Independent policy test](../logs/phase-05-docker-policy.log)

| Component | Observed result |
| --- | --- |
| Docker CLI / Engine | 29.10.1 / 29.10.1, API 1.57 |
| containerd / runc | 2.4.2 / 1.5.3 |
| RootlessKit / Buildx | 3.3.0 / 0.39.1 |
| Ubuntu prerequisites | `uidmap` 1:4.8.1-2ubuntu2.2, `slirp4netns` 1.0.1-2 |
| Service / context | `asrlab-docker-rootless.service` / `asrlab-rootless` |
| Socket | `unix:///run/user/1000/asrlab-docker/docker.sock` inside private mode-0700 directory |
| Isolation | Rootless, cgroup v2 with systemd, built-in seccomp |
| Storage driver | OverlayFS via the containerd image store |
| Docker data | `/home/matisse/.local/share/asrlab-docker/data` |
| containerd data | `/home/matisse/.local/share/asrlab-docker/data/containerd/daemon` |
| Disk available | 33.03 GB at preflight, 32.62 GB after engine install, 32.10 GB after image build |

The approved system changes installed the two Ubuntu prerequisites and added a drop-in scoped to `user@1000.service` to delegate `cpu memory pids`. A daemon reload applied delegation with the original Gateway still running. The installer used official Docker static archives and the official Buildx release. It starts a transient user service and creates an isolated CLI context. The official static distribution requires explicit future updates. [Docker Ubuntu guidance](https://docs.docker.com/engine/install/ubuntu/) · [Docker binaries](https://docs.docker.com/engine/install/binaries/) · [Rootless mode](https://docs.docker.com/engine/security/rootless/) · [Docker 29 security release](https://docs.docker.com/engine/release-notes/29/)

The first verifier exited 4 because its JSON field used the wrong capitalization. The corrected verifier and container smoke passed. OpenClaw's first disposable container also stopped because installation had masked the executable mode on `docker-init`. After checking the binary against the official archive and obtaining approval, its upstream mode 0755 was restored. The subsequent OpenClaw-created container started as a non-root user and retained the expected security settings. [OpenClaw policy log](../logs/phase-05-openclaw-policy.log)

The minimal official hello-world image resolved to `sha256:1e4c05b897a751332ce85c7e9449da2d93514ea2dea6dbb0e2753c9e949b2bfa`. The host exposure check found only Ollama and OpenClaw loopback listeners on the reviewed ports. CPU quota enforcement was verified using the kernel interface inside the container, alongside the memory and PID limits. CPU pinning and per-device I/O throttling are outside the configured policy. [Infrastructure verification](../logs/phase-05-infrastructure-check.log)
