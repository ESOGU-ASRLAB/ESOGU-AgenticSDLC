# Windows removal and Linux storage expansion

## Phase 1 status on 4 December 2026

Ubuntu is running from its own UEFI entry and ext4 root. The accessible ASRLab backup was created and verified on the WD Elements disk. The Windows user inventory, BitLocker and recovery assessment, raw GPT backup, EFI file backup and exact Ollama manifest files still require administrator access. Phase 1 remains open.

### Observed partition layout

The internal device is the Crucial CT1000P3PSSD8 at `/dev/nvme0n1`, 1,000,204,886,016 bytes with GPT disk ID `b69d375e-ce44-42c9-8a4b-b4da64d066a7`. Sector size is 512 bytes. The sector ranges below are inclusive and were read from sysfs.

| Partition | Size | First–last sector | Type and current use | Filesystem UUID | PARTUUID |
| --- | ---: | --- | --- | --- | --- |
| `nvme0n1p1` | 100 MiB | 2048–206847 | EFI System Partition, FAT32, mounted at `/boot/efi` | `C40E-2BD8` | `acc34f4b-e538-4bd4-a00f-0c96e2b5fdf6` |
| `nvme0n1p2` | 16 MiB | 206848–239615 | Microsoft Reserved, no filesystem UUID reported | — | `08c8fd8a-82df-4140-98ca-9bcd1385ac06` |
| `nvme0n1p3` | 830.04 GiB | 239616–1740963839 | Microsoft Basic Data, NTFS, unmounted. Main Windows partition by layout, pending file verification. | `4A680FB6680FA035` | `04b85b6d-efea-4240-a53c-b41f12712976` |
| `nvme0n1p4` | 745 MiB | 1740963840–1742489599 | Windows recovery type, NTFS, unmounted | `10BCB3F4BCB3D308` | `13836bc0-3f94-47a5-93f1-f416fb4ba452` |
| `nvme0n1p5` | 100 GiB | 1742489600–1952204799 | Ubuntu root, ext4, mounted at `/` | `7afa5445-ca86-4b63-a205-0174f2405361` | `a047f50f-41d0-40b1-b0ea-3c9863ece3e1` |

The WD Elements 2621 external disk uses GPT disk ID `546de28c-26b7-4b48-8dfa-decbf15625ca`. Its 931.48 GiB partition `/dev/sda1` has filesystem UUID `F01A12D61A1299A4` and PARTUUID `9c8f4681-b031-4d65-949c-2fb05c9d83f5`. The host mounts it at `/media/matisse/New Volume` with NTFS3 and read/write access. The verified archive directory is owned by `matisse` with mode 0700. After backup it had 999,845,634,048 bytes free, about 931.18 GiB. Ubuntu root had 18,586,824,704 bytes free, about 17.31 GiB, against the 15 GiB reserve.

### Boot evidence

`BootCurrent` is `0002`. Boot order is `0002,0000`. The Ubuntu entry points to `\EFI\ubuntu\shimx64.efi` on p1. The separate Windows entry points to `\EFI\Microsoft\Boot\bootmgfw.efi` on the same partition. The running kernel command line and Ubuntu GRUB stanza both identify the p5 filesystem UUID. The Windows GRUB stanza is a separate chainloader. This verifies the Ubuntu boot path for the current boot. A post-change cold boot still requires a separately approved reboot with console access and recovery media available.

### Verified backup and outstanding items

- The encrypted archive is at `/media/matisse/New Volume/ASRLab-Archive/phase1-20261204-121549/accessible-sources.tar.gz.gpg`. Its size is 13,633,183 bytes and SHA-256 is `08b693053fa394a0da375a649b2c9e92a367135cc1c52e1e823d80a377ebd0ec`. The external copy was decrypted as a stream and all 3,829 archive members matched the captured hashes. A fresh checksum run independently passed. The archive uses AES-256.
- The archive includes accessible project source, local history and audit files, ordinary-user systemd units, selected Ubuntu configuration, `fstab`, GRUB configuration, the enumerated GPT layout, a normalized EFI boot-entry inventory and the three installed Ollama registry digests. SQLite online backups covered 41 databases, including both controller databases. Each snapshot passed SQLite integrity checking.
- The archive has the exclusions and omissions in its verification receipt, including caches and transient sidecars, unreadable paths, symlinks, and one file that disappeared during the snapshot. The first attempt stopped because Ubuntu's older Python SQLite reader lacked a schema function. The successful attempt verified the restored databases with installed SQLite 3.54.1. The earlier attempt did not produce a verified archive.
- The recovery key is in the ignored local directory `.asrlab-openclaw/backup-keys/` with mode 0600. The key must be accessible independently of the internal disk through the institution's approved recovery process before any destructive work. The current key location survives the planned change to p3, but it is on the NVMe.
- Current EFI variables and sector layout are inventory evidence. Capture and verify the exact GPT metadata and EFI directory separately. The model registry inventory records all three digests, but the exact manifest bytes and blob checksums are still pending. The WD archive does not yet contain Windows user files or a Windows partition image.
- Although Linux reports an NTFS signature, this alone does not prove that all Windows user data is accessible or that a Microsoft-account recovery key, BitLocker, EFS or Windows Recovery Environment can be discarded. Inspect p3 and p4 with the separately authorized read-only commands, inventory Windows user profiles and protected folders with the institutional owner, and confirm which data and recovery material must be retained. Use a non-recovering read-only path for an unclean or hibernated NTFS source. [Ubuntu NTFS documentation](https://manpages.ubuntu.com/manpages/jammy/man8/mount.ntfs.8.html)
- WD free space is sufficient for a raw p3 partition image of 891,250,802,688 bytes together with the three reported model sizes totaling 39,101,961,246 bytes and the small configuration archives. A raw image of the **entire** 1 TB NVMe exceeds current WD free capacity by 359,251,968 bytes even before adding backup overhead. If a partition image is used, verify a source/target checksum and perform a read-only restore test. Confirm browsable copies or the institution's recovery process for encrypted data.

### Proposed destructive boundary for Phase 2

1. Require institutional authorization, completed preservation checks, confirmed recovery key access and approval of the exact target. Recheck disk model and GPT ID, p3 PARTUUID, inclusive sectors 239616–1740963839, source filesystem UUID `4A680FB6680FA035`, absence of any p3 mounts or open holders, and the expected EFI and Ubuntu mounts immediately before any write.
2. Change **only p3** from Microsoft Basic Data to Linux filesystem data and create ext4 within its existing boundaries with label `asrlab-data`. This erases Windows and files on p3. Preserve p1 and p5, and retain the 16 MiB p2 and 745 MiB p4 as recovery metadata pending a separately reviewed deletion request. Retain the Microsoft EFI files and existing firmware entries for recovery through the first Ubuntu boot verification.
3. Record the newly generated ext4 filesystem UUID and mount it persistently at `/srv/asrlab-data`. Keep the underlying root filesystem mountpoint owned by root and unwritable by the Ollama user. Verify the mounted filesystem and add a bounded device timeout. Gate Ollama on the mount with a systemd mount dependency and a mountpoint check, and validate the expected UUID in the startup check. With approved reboot access, confirm Ubuntu and the data mount before retiring the stale Windows menu entry. [systemd mount configuration](https://freedesktop.org/software/systemd/man/latest/systemd.mount.html) · [systemd unit dependencies](https://www.freedesktop.org/software/systemd/man/latest/systemd.unit)
4. In Phase 3, copy the existing Ollama model store with manifests and blobs, verify source and target SHA-256, then switch Ollama to the new store during a drained maintenance window. Keep the prior store through verification and handle its removal separately. Verify the exact three model tags and service behavior, including a failed-mount check that leaves root unwritten. Ollama, SSH, RustDesk, rootless Docker, OpenClaw Gateway, native worker and dashboard were all active at the Phase 1 backup check.
5. Keep Qwen4 installation gated on successful storage migration and service verification. Determine a compatible model artifact, exact size and local hardware requirements before downloading. [Official Qwen model card](https://huggingface.co/Qwen/Qwen4-35B-A3B)

No source partition, partition table, mount definition, EFI entry, model or service was changed during this phase.
