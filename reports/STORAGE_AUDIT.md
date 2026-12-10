# Storage audit and archival proposal

Read-only inspection on 3 December 2026 found **15.64 GiB of free internal space**, about **654 MiB above the 15 GiB reserve**. This supports the planning packet. Before each future build or packaging operation, estimate incremental layers, temporary files and evidence growth. Stop before starting an operation whose peak footprint would bring free space below 15 GiB. Recheck the reserve before large writes and after each stage. The currently installed sandbox image is available locally. The offline application image and its build footprint still need verification.

## Internal disk

| Item | Observed size |
| --- | ---: |
| `/dev/nvme0n1p5`, ext4 mounted at `/` | 105,089,261,568 bytes filesystem capacity |
| Available internal space | 16,792,035,328 bytes |
| Reserve | 16,106,127,360 bytes |
| Headroom at inspection | 685,907,968 bytes |
| Ollama installed manifest sizes, summed | 39,101,961,246 bytes |

The Ollama value sums the installed manifests reported by the local API. Shared layers can make the physical model-store total smaller. The service-owned model directory was unreadable as the normal account, so its physical allocation was unavailable. The largest readable directory totals below can overlap with their own subdirectories. Permission restrictions made the host directory scan partial.

| Readable location | Allocated size |
| --- | ---: |
| `/usr` | 12.39 GiB |
| `/var` | 8.72 GiB |
| `/home/matisse` | 5.79 GiB |
| `/opt` | 3.75 GiB |
| `/tmp` | 1.75 GiB |
| `/var/log/journal`, part of `/var` | 3.99 GiB |
| `/var/lib/snapd`, part of `/var` | 3.42 GiB |
| `/opt/asrlab/ollama`, part of `/opt` | 2.49 GiB |
| `/home/matisse/.vscode/extensions`, part of home | 2.05 GiB |
| Project workspace, including Git | 18.43 MiB |

The archive payload is about 4.74 MiB. An external copy provides a redundant evidence record. The copy itself releases no internal space. [Archive manifest](../state/reference_implementation/proposal-1/PROPOSED_ARCHIVE_MANIFEST.json)

## External archive disk

| Property | Observation |
| --- | --- |
| Device | WD Elements 2621, `/dev/sda`, 1,000,170,586,112 bytes |
| Partition | `/dev/sda1` |
| UUID | `F01A12D61A1299A4` |
| Mount | `/media/matisse/New Volume` |
| Filesystem | NTFS mounted with `ntfs3` |
| Available | 999,859,277,824 bytes, about 931.19 GiB |
| Archive directory | `/media/matisse/New Volume/ASRLab-Archive`, mode `0700`, owner `matisse:matisse` |
| Effective access | Host mount reported `rw` and the normal-user write access check passed. The workspace sandbox presents a read-only view. |

Access was checked without creating a file. No write, move, deletion or remount was performed. [Prior storage inventory](STORAGE_INVENTORY.json)

## Proposed checksum-verified copy

1. Obtain separate approval for the manifest and USB destination. Recheck the UUID, mount driver, writable state, capacity and directory identity before opening it. Abort if the mount has changed or the volume is absent.
2. The frozen manifest records relative paths, byte lengths and SHA-256 hashes for 958 proposed historical files, including evidence, inactive import ZIPs and selected reports and logs. Independently screen text and the contents of ZIPs for sensitive material before copying. Exclude private runtime directories, model weights, active source trees, active databases and SQLite sidecars. A separate reviewed SQLite Backup API snapshot can preserve committed workflow records if independently authorized.
3. Use a fresh private staging directory on the external volume. Stream allowlisted regular files directly while preserving relative paths. Verify source hashes before and during copying, and recheck mount identity while the destination is open. Refuse symlinks, existing destination files, unexpected paths or source drift.
4. Flush each output and verify every hash, byte count and the complete destination file set by reading the USB copy back. Write the verified checksum index and manifest digest, then publish under a new archival name on the same volume. A staged partial copy is incomplete and cannot serve as archive evidence.
5. Record a verification receipt with the UUID, manifest digest, counts, read-back results and archive location. Preserve originals in place. Any future move or deletion requires explicit separate authorization.

The existing archive helper supplies mount and checksum-control patterns. Its current report-only allowlist does not cover this nested evidence manifest, so any approved copy needs a reviewed manifest-aware operator. [Existing backup entrypoint](../scripts/11_backup_artifacts.sh) · [Exact proposed copy list](../state/reference_implementation/proposal-1/PROPOSED_ARCHIVE_MANIFEST.json)
