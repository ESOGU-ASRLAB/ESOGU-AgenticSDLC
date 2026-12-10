# Native agent ownership gate

The nonroot ownership fixture reproduced OpenClaw's host-side read failure without using inference. The sandbox created and atomically edited a mode-0600 file, and both expected byte hashes matched inside the sandbox. The host process received `EACCES` on both fixture variants. The second variant added a default ACL for host UID 1000. The inherited entry was present on the file, but its effective permissions were empty because the mode-0600 creation masked the ACL. The fixture used private directories with individually granted ACL entries. [Fixture runner](../scripts/19_verify_native_ownership.py) · [Measured results](../state/native_openclaw/ownership-fixture-01/OWNERSHIP_FIXTURE.json)

| Identity on this workstation | Container UID:GID | Host UID:GID |
| --- | --- | --- |
| Approved nonroot sandbox worker | `1000:1000` | `100999:100999` |
| Proposed edit-only writer | `0:0` | `1000:1000`, the ordinary `matisse` account |

The installed OpenClaw 2026.11.13 bundle separates sandbox mutation from persisted file verification. The Docker filesystem bridge writes inside the container, then the verifier reads the persisted regular file through the host-backed path. The installed Docker backend derives the container ID from the workspace owner when `docker.user` is unset. Here that default would still use container UID 1000. I found no supported setting in the installed Docker backend that maps a nonzero container UID to host UID 1000 or makes this verifier read newly created files as their subordinate owner. Podman's separate keep-ID backend is documented and is uninstalled here. It would change the approved Docker backend. [OpenClaw Docker sandbox guidance](https://docs.openclaw.ai/install/docker/sandbox-and-troubleshooting) · [Docker rootless UID/GID mapping](https://docs.docker.com/engine/security/rootless/uid-gid-mapping) · [OpenClaw Podman backend](https://docs.openclaw.ai/gateway/sandboxing/podman-backend)

## Proposed approval

Test container UID/GID `0:0` only for a fresh, disposable Developer file-editing session. The host kernel maps that identity to ordinary UID/GID 1000 and the agent still has the additional identity authority of UID 0 inside the namespace. Keep command execution disabled in that session. Use a private synthetic workspace and the pinned rootless image with network disabled, a read-only root, all capabilities dropped, no-new-privileges, seccomp and existing resource limits. Keep the read-only command-execution and verification sessions at `1000:1000`. Leave the current Gateway, existing profiles, SSH, RustDesk and workflow records in place. [Staged overlay](../configs/native-edit-mapped-writer.proposed.json)

After explicit approval, first verify creation, host readability, subsequent edit and exact bytes against a new mode-0600 fixture. Then run one bounded native acceptance trial with a real source-code repair and independent verification. The authorization requested here concerns only the disposable ownership fixture and acceptance trial. A persistent role policy change has a separate scope.

## Service maintenance preparation

Both staged user-service definitions passed `systemd-analyze --user verify`. The active Docker and OpenClaw services still use transient units. During an authorized maintenance window, first ensure that no agent turn, sandbox command, or inference client is active, and verify the current endpoints, persistent state paths and launch configuration. Stop the two transient units, activate the staged persistent units, and verify the same Docker socket, rootless isolation and loopback Gateway. Exercise a controlled restart and reconcile any interrupted work before re-enabling job intake.

Docker jobs and OpenClaw Gateway clients could be interrupted during the change. If either unit fails its health checks, stop and disable the new units, preserve data and receipts, and restore the original transient launch paths. Keep SSH and RustDesk untouched during the maintenance window. A reboot and boot verification require separate authorization. This maintenance has been prepared and awaits a later authorization after the native ownership gate. [Rootless Docker unit](../configs/systemd/asrlab-docker-rootless.service) · [OpenClaw Gateway unit](../configs/systemd/asrlab-openclaw-phase04.service)
