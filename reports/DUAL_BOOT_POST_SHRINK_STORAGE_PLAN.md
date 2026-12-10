# Dual-boot storage expansion after Windows shrink

Recorded on 4 December 2026 in Istanbul. Ubuntu booted successfully after the resize. This checkpoint records read-only inspection and the proposed write target.

## Observed disk layout

The Crucial CT1000P3PSSD8 is `/dev/nvme0n1`. Its GPT disk ID is `b69d375e-ce44-42c9-8a4b-b4da64d066a7` and its logical sector size is 512 bytes. The administrator read-only `sfdisk --verify /dev/nvme0n1` returned exit code 0 and reported no GPT errors.

| Entry | Inclusive logical sectors | Identity and status |
| --- | --- | --- |
| p1 EFI | 2048–206847 | FAT32 UUID `C40E-2BD8`. Mounted by Ubuntu. The EFI backup contains both bootloaders. |
| p2 Microsoft Reserved | 206848–239615 | Preserved at its backed-up coordinates. |
| p3 Windows | 239616–419670015 | NTFS UUID `4A680FB6680FA035`. 200 GiB. Its start sector and PARTUUID match the backup. |
| Unallocated | 419670016–1740963839 | 1,321,293,824 sectors, 676,502,437,888 bytes, 630.041992 GiB. |
| p4 Windows Recovery | 1740963840–1742489599 | NTFS UUID `10BCB3F4BCB3D308`. Its boundaries and PARTUUID match the backup. |
| p5 Ubuntu | 1742489600–1952204799 | ext4 UUID `7afa5445-ca86-4b63-a205-0174f2405361`. Mounted as root. The online ext4 error counter was zero. |

All five partition identities match the archived GPT. The intended reduction of p3 is the only boundary difference. Ubuntu booted via `0002`, and the UEFI order is `0002,0000` with Windows Boot Manager still present and no pending one-time override. This verifies the Ubuntu boot path and presence of the Windows boot entry. Windows running at the new size and the Windows Recovery association require Windows evidence.

## Verified backups and remaining evidence

- The WD Elements NTFS volume, UUID `F01A12D61A1299A4`, was used for checksum readback. The saved GPT exports, both EFI bootloaders, three pinned Ollama manifests, ASRLab configuration archive and controller checkpoints passed their recorded checksum checks.
- The earlier ASRLab backup includes selected Ubuntu configuration and independently checked SQLite snapshots. Keep the existing backup and recovery credentials available through approved storage.
- Record evidence of the verified important Windows user-file backup, including its destination or receipt and checksum result. The Linux inspection did not locate the expected named backup directory. A summary of an approved alternate backup is sufficient.
- Record the Windows boot result after the shrink, C: used and free space, clean dirty-flag and CHKDSK results, BitLocker status and recovery-key availability if protected, the Fast Startup setting and full shutdown result, and the WinRE status. Windows Disk Management's successful resize establishes that Windows supported the applied shrink. Keep recovery keys and private filenames out of the report.
- After these checks, capture and validate a fresh post-shrink GPT snapshot in the workspace before any write. The archived pre-shrink layout remains available as historical evidence. It does not describe the current NTFS geometry.

## Exact write target for confirmation

Create GPT entry **6**, expected as **`/dev/nvme0n1p6`**, at **419670016–1740963839 inclusive** with GPT Linux filesystem type `0fc63daf-8483-4772-8e79-3d69d8477de4` and partition label `asrlab-data`. The start is 1 MiB aligned. Format only the confirmed new partition as **ext4**, filesystem label `asrlab-data`. Use only the gap directly after p3. The smaller free regions are outside the approved target.

Immediately before creation, recheck the disk identity, current GPT, free gap, job state and available root space. After creating the entry, read back all partition boundaries and identities, confirm the new device is the exact p6 on the Crucial NVMe, and check expected blank state with a read-only signature probe. If the kernel does not expose the expected layout, or if there is unexpected metadata or a geometry mismatch, stop before formatting. The write scope excludes p1 through p5, the UEFI boot entries and the WD backup disk.

## Persistent storage and Ollama cutover

1. Read the ext4 UUID from the new device and add a UUID-based `/etc/fstab` entry for `/srv/asrlab-data`. Use a bounded device timeout and keep the mount nonessential to Ubuntu boot. The root-owned underlying mount point must deny writes by the Ollama service account. Verify the effective mount source before creating the Ollama subdirectories.
2. Record the active Ollama configuration, path layout, three local tags and both controller queues. Drain inference and jobs before the final copy and cutover. The source is `/var/lib/ollama/models`. Use the new ext4 filesystem for the model copy and verification artifacts. Read source and destination with SHA-256 and compare exact relative paths, file types, manifest digests, model blobs and any links, preserving ownership and permissions. Use the original store for rollback until a separately authorized retention decision.
3. Configure Ollama with `OLLAMA_MODELS=/srv/asrlab-data/ollama/models`, a dependency and ordering on the fstab-generated mount unit, a mountpoint assertion, and a startup check for the approved ext4 UUID and the intended directory. Verify that stopping the mount stops Ollama and that starting Ollama with unavailable or mismatched storage cannot write under the underlying root mount point. Retain the existing loopback binding, cloud disablement and single concurrent inference setting. Keep the previous service configuration for rollback.
4. Verify the destination store, API model digests and service restarts after cutover. At inspection the controllers had no ready, running or reconciliation-required work, the dashboard health check passed, and Ollama, SSH, RustDesk, rootless Docker, OpenClaw Gateway, native worker and dashboard were active. Recheck them after integration and at an explicitly authorized reboot to verify persistent mounting. Recheck both OS boot paths and the 15 GiB root reserve. Root had 20.43 GiB available during this inspection.
5. Begin Qwen4 artifact selection and local inference testing only after the storage and service checks pass. Verify the official model identity, runtime and hardware fit, download footprint, and local-only controls before downloading. Keep the new model and temporary model artifacts on the dedicated filesystem.

The current checkpoint ends before partition creation, formatting, fstab changes, model migration or service changes.
