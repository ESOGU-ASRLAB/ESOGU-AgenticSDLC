# Phase 05 storage strategy

The internal Crucial NVMe contains the Ubuntu ext4 root and other partitions. The WD Elements 2621 is a separate 1 TB USB drive. Linux identifies its mounted NTFS volume by UUID `F01A12D61A1299A4` at `/media/matisse/New Volume`. The mount used the `ntfs3` driver in read/write mode with `nosuid,nodev` and owner IDs 1000:1000. The 5,000 Mbit/s figure is the negotiated USB bus speed. [Storage inventory](STORAGE_INVENTORY.json)

The authorized 64 MiB test measured **110.58 MB/s** sequential write with an explicit flush and **130.59 MB/s** direct sequential read. The result is one bounded sample and may vary with drive cache, placement, and file size. The benchmark removed its unique temporary file. The external volume had 999.86 GB available. [Storage benchmark](STORAGE_BENCHMARK.json)

| Location | Data |
| --- | --- |
| Internal NVMe | Ollama model weights under `/var/lib/ollama/models`, OpenClaw runtime, active rootless Docker images and containers, live SQLite databases, active workspaces and repositories, current logs and checkpoints |
| External USB | Approved archive copies of reports, completed projects, verified SQLite snapshots, model backups and Docker export archives |

The approved archive directory is `/media/matisse/New Volume/ASRLab-Archive`. It was created with mode 0700 as observed on this mount. NTFS is suitable for archive files and checksums. Keep active Linux workloads on ext4, where Unix permissions and filesystem semantics are predictable. Maintain a 15 GiB internal reserve.

The backup command defaults to a dry run. It checks the mountpoint, UUID, filesystem, write status, available bytes, and opened directory's device identity. The write path uses directory descriptors on the external filesystem, verifies SHA-256 after copying, and publishes a timestamped destination after verification. A failure can leave an incomplete `.partial` directory. Recovery preserves originals and earlier archives. SQLite snapshots use the Backup API when explicitly selected. The allowlist excludes private configuration, credentials, model weights, and container storage. Ollama, OpenClaw, and Docker depend only on internal storage. [Storage config](../configs/storage.json) · [Backup entry point](../scripts/11_backup_artifacts.sh) · [Storage tests](../tests/test_storage_management.py)
