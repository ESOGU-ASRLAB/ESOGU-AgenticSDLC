# ASRLab dual-boot storage integration

## Approved changes

The operator confirmed a full Windows shutdown and verified important Windows user-file backups. The approved target was GPT entry 6 on the Crucial CT1000P3PSSD8, at sectors 419670016–1740963839 inclusive. The GPT ID is `b69d375e-ce44-42c9-8a4b-b4da64d066a7`. The approved plan has SHA-256 `ac37a89c8076945df68e76b9a35db28ccf9eff2a8ab2d1d6060de2f250b81262`.

Post-write GPT verification returned exit 0. Comparing the before-and-after GPT after excluding p6 returned an exact match. The new partition UUID is `685503f5-1cd8-2f4c-b08e-761760de9acc`. Only p6 was formatted. The ext4 filesystem UUID is `83664310-3c14-487b-8fc2-804fd492cd3c` and its label is `asrlab-data`. The privileged write operations did not open the external WD disk.

The GPT partition creation attempt initially stopped before writing because util-linux expects `--lock=yes` for its optional argument. A sparse-file rehearsal verified the corrected invocation, including the no-write dry run and the unchanged existing entries. The first fstab validation also stopped before committing because the target mount directory was absent. The corrected script ensured the new directory existed and was unwritable by Ollama before validation. The preceding fstab was preserved.

## Persistent mount and model copy

The fstab entry uses the new ext4 UUID, a ten-second device timeout, `nofail`, `nosuid`, `nodev`, and `noexec`. It mounts at `/srv/asrlab-data`. The bare mount directory is root-owned and unwritable by the Ollama service user. The swapfile warning from the fstab verification referred to the existing swap entry. There were zero parse errors and zero validation errors in the accepted fstab.

The initial rsync staged 39,101,976,369 bytes, including three relative tag symlinks. Both model-store trees passed full SHA-256 verification for 15 content-addressed blobs and 37 paths, with 39,101,976,102 regular-file bytes hashed per store. All links and relevant ownership, modes, and extended attributes were compared. The first Ollama cutover attempt rolled back and restarted the original service when its startup check rejected the service namespace's own writable bind mount. The corrected check compares the backing device while still requiring the approved ext4 root mount and exact model path.

The corrected cutover and mount recovery test passed. Stopping the mount stopped Ollama. An attempted start with the mount unit masked failed as intended. After removing the temporary mask, starting Ollama remounted the approved filesystem and returned the three original model digests. Ollama is bound to `127.0.0.1:11434` with cloud disabled, one parallel request and one loaded model maximum.

## Reboot checkpoint

The active and enabled services were Ollama, SSH, RustDesk, rootless Docker, OpenClaw Gateway, native worker, and dashboard. SSH was listening on port 22 and the Gateway and dashboard health checks passed. Both controller queues were idle. All three pinned Ollama tags passed their local show and digest checks. Ubuntu remains first in UEFI BootOrder `0002,0000`. The pre-reboot boot ID is `3000b490-a6f8-45bf-9b6b-4c79786944d9`. Available space was 20.21 GiB on root and 576.35 GiB on the data mount.

The explicitly authorized Ubuntu reboot completed. The new boot ID was `b40335dd-38f0-4f83-8c1f-5186184167bc`. The approved ext4 UUID mounted read-write at startup, all seven services were active and enabled, and the OpenClaw and dashboard health checks passed. SSH was listening and RustDesk was active. A remote RustDesk session was outside the local check. The rootless Docker daemon retained its local UNIX socket and cgroup controls. All pinned models passed the local metadata and digest checks. UEFI still listed Ubuntu first and Windows Boot Manager second, and the restored GPT exactly matched the saved six-entry partition table. The existing Windows filesystem was checked before integration and its GPT entry was verified unchanged.

The new ext4 filesystem reported clean and both ext4 kernel error counters were zero. A fresh source-to-destination SHA-256 pass verified all 15 blobs and 37 paths after reboot. Root had 20.23 GiB free, and the data mount had 576.35 GiB free before Qwen4 staging.

Receipts are under `state/evidence/dual-boot-storage-20261204/`, including `post-reboot-services.txt` and `post-reboot-integrity.txt`. The original model store is retained for rollback. The completed storage checks cleared the gate for an isolated Qwen4 trial.
