# Post-shrink preflight evidence

Recorded on 4 December 2026 in Istanbul. [Storage plan](DUAL_BOOT_POST_SHRINK_STORAGE_PLAN.md) SHA-256 is `ac37a89c8076945df68e76b9a35db28ccf9eff2a8ab2d1d6060de2f250b81262`.

## Windows operator report

Windows booted after shrinking. C: has 200 GiB capacity and approximately 137.86 GiB free. `CHKDSK /scan` repaired inconsistencies online, reported zero bad sectors and requested no further repair. The Windows dirty flag cleared. BitLocker was fully decrypted with protection off. Hibernation and Fast Startup were disabled, and WinRE was enabled. These are operator-reported Windows results.

## Ubuntu verification

| Check | Result |
| --- | --- |
| `sfdisk --verify /dev/nvme0n1` | Exit 0, no GPT errors, five entries in use. |
| `sfdisk --list-free --output Start,End,Sectors /dev/nvme0n1` | Exit 0. The selected gap is sectors 419670016–1740963839 inclusive, 1,321,293,824 sectors of 512 bytes, or 630.041992 GiB. |
| `sfdisk --dump /dev/nvme0n1` and kernel partition geometry | GPT disk ID `b69d375e-ce44-42c9-8a4b-b4da64d066a7`. All p1–p5 boundaries and identities match the post-shrink plan. Windows Recovery retains its required partition attributes. |
| `ntfsinfo -m /dev/nvme0n1p3` | Exit 0. NTFS 3.1 volume flags were `0x0000`, with the dirty bit clear. |
| `ntfsls --all --system --path / /dev/nvme0n1p3` | Exit 0. The root directory contained no `hiberfil.sys`. The audit retained only the presence result. |
| `ntfs-3g.probe --readonly /dev/nvme0n1p3` | Exit 0. The device remained unmounted. |
| Ubuntu ext4 and capacity | The mounted root error counter was zero and `df -B1` reported 21,897,060,352 bytes available, about 20.39 GiB. |
| WD backup checks | The WD filesystem was mounted read-only. All four `sha256sum --check --strict --status` runs returned 0 for the administrator, Ollama manifest, controller-checkpoint and earlier encrypted ASRLab backup sets. |

The clear dirty bit, absence of a hibernation file and reported disabled Fast Startup support a clean Windows exit. The exact Windows shutdown action still needs operator confirmation. [NTFS-3G volume inspection source](https://github.com/tuxera/ntfs-3g/blob/2021.8.22/ntfsprogs/ntfsinfo.c) · [NTFS-3G directory inspection source](https://github.com/tuxera/ntfs-3g/blob/2021.8.22/ntfsprogs/ntfsls.c)

The Windows user-file backup remains an operator verification item. The expected backup directory pattern was absent from the inspected WD archive. An independently verified backup at another approved location can satisfy the check.

The intended write target is new GPT entry 6, expected at `/dev/nvme0n1p6`, at the exact gap above. Await the Windows backup and shutdown confirmation and the operator's approval of that entry and its ext4 format. The preflight made no changes to the partition table, Windows filesystems, WD disk or services.
