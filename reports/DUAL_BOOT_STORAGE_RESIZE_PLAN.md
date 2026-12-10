# Dual-boot storage expansion plan

**Status on 4 December 2026.** Windows removal is canceled. This plan supersedes the proposed destructive steps in [the original Phase 1 report](WINDOWS_REMOVAL_PHASE1.md). No partition, boot entry, service or mount configuration changed during this inspection.

## Confirmed disk and target

The Crucial CT1000P3PSSD8 NVMe has GPT ID `b69d375e-ce44-42c9-8a4b-b4da64d066a7` and 512-byte sectors. Ubuntu booted as UEFI entry `0002`. The boot order is `0002,0000`, with Windows Boot Manager still registered as `0000`. Both entries point to separate bootloaders on the p1 EFI partition.

| Existing partition | Current location, inclusive LBAs | Resize plan |
| --- | --- | --- |
| p1 EFI, 100 MiB | 2048–206847 | Preserve the partition, files and both boot entries. |
| p2 Microsoft Reserved, 16 MiB | 206848–239615 | Preserve. |
| p3 NTFS, 830.04 GiB | 239616–1740963839 | Windows Disk Management would shrink the existing volume from its end. Preserve the start, data, NTFS type and partition identity. |
| p4 Windows Recovery, 745 MiB | 1740963840–1742489599 | Preserve and verify the WinRE association from Windows. |
| p5 Ubuntu ext4, 100 GiB | 1742489600–1952204799 | Preserve the partition, filesystem, UUID and mount. |

The p3 PARTUUID is `04b85b6d-efea-4240-a53c-b41f12712976` and its Linux-detected filesystem UUID is `4A680FB6680FA035`. Windows should identify this partition by the matching disk, 122,683,392-byte offset and 891,250,802,688-byte current size. Confirm the Windows OS volume letter locally before using the commands below.

| Calculated target | Value |
| --- | --- |
| Windows partition size | 200 GiB, or 214,748,364,800 bytes |
| Expected shrinking amount | 645,163 MiB, which Disk Management labels MB |
| Expected Windows LBAs | 239616–419670015 |
| Expected free gap LBAs | 419670016–1740963839 |
| Planned AI partition, gross | 630.041992 GiB, or 676,502,437,888 bytes, before ext4 overhead |

The calculated AI start is 1 MiB aligned. These values assume the observed capacity and exact target. Read the actual disk geometry again after Windows shrinks its volume. A GPT entry created later in this gap may take number 6, so identify the new filesystem by its measured boundaries and UUID.

## Windows preflight and current evidence

| Check | Observed result | Required confirmation |
| --- | --- | --- |
| NTFS and Windows volume identity | Ubuntu's cached udev metadata reports NTFS on unmounted p3. The raw partition is unreadable to the ordinary account. | Match the Windows system volume to the physical disk, partition offset and size. Obtain used and free bytes. |
| BitLocker or device encryption | Unknown. The NTFS probe alone is insufficient. | Record conversion and protection status. If protected, the institution must confirm offline recovery-key access and its required maintenance procedure. Recovery keys stay out of outputs and the repository. |
| Fast Startup and hibernation | Unknown from the running Ubuntu session. | Check the setting and available sleep states in Windows. Use a full shutdown when returning to Ubuntu after approved Windows work. |
| Filesystem health and startup recovery | Unknown. Windows has not booted in this inspection. | Record the dirty bit, the read-only filesystem check, and the WinRE status. Resolve errors in a separate authorized maintenance step before shrinking. |
| Supported minimum and maximum shrink | Unknown. Free space alone cannot show whether NTFS files can move. | Collect `SizeMin`, `SizeMax` and the amount available in Disk Management's **Shrink Volume** dialog. Close the dialog without applying the shrink. |

After an approved reboot with physical or out-of-band console access, perform these checks in an administrator PowerShell session under the institution's authorized account. The commands use Windows' actual system drive and read status. Use Disk Management afterward to confirm the numeric shrink limit for that same partition.

```powershell
$drive = $env:SystemDrive.TrimEnd(':')
$partition = Get-Partition -DriveLetter $drive
$partition | Select-Object DiskNumber, PartitionNumber, Offset, Size, GptType
Get-Disk -Number $partition.DiskNumber | Select-Object Number, FriendlyName, UniqueId, Size, PartitionStyle
$volume = Get-Volume -DriveLetter $drive
$volume | Select-Object DriveLetter, FileSystem, HealthStatus, Size, SizeRemaining,
    @{Name='UsedBytes'; Expression={ $_.Size - $_.SizeRemaining }}
Get-PartitionSupportedSize -DriveLetter $drive | Select-Object SizeMin, SizeMax
manage-bde -status $env:SystemDrive
powercfg /a
reg.exe query 'HKLM\SYSTEM\CurrentControlSet\Control\Session Manager\Power' /v HiberbootEnabled
fsutil dirty query $env:SystemDrive
chkdsk $env:SystemDrive
reagentc /info
```

A missing Fast Startup registry value is inconclusive. Confirm the setting under Windows Power Options and applicable policy. `chkdsk` here is the no-repair status check on the running volume. A dirty volume, inconsistent health results, active encryption conversion, unverified recovery access, or unavailable shrink amount keeps the resize gated. Microsoft notes that the paging file and shadow-copy data can limit shrinking. If Windows reports less than 645,163 MiB available, leave the partition unchanged and review whether a larger Windows target is preferable. [Microsoft Disk Management guidance](https://learn.microsoft.com/windows-server/storage/disk-management/shrink-a-basic-volume) · [Supported partition sizes](https://learn.microsoft.com/en-us/powershell/module/storage/get-partitionsupportedsize?view=windowsserver2025-ps) · [BitLocker status](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/manage-bde-status) · [Fast Startup and full shutdown](https://learn.microsoft.com/en-us/troubleshoot/windows-client/setup-upgrade-and-drivers/fast-startup-causes-system-hibernation-shutdown-fail) · [Filesystem check](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/chkdsk)

The 200 GiB target also requires enough free space at that size for Windows updates and ordinary institutional workloads. Confirm with the Windows owner that 200 GiB minus measured used bytes leaves acceptable operating headroom.

## Backup status and completion

- The encrypted ASRLab, selected Ubuntu configuration and database archive on WD Elements revalidated against its SHA-256. It contains 3,829 verified members and 41 checked SQLite snapshots. The earlier key is in an ignored private local directory. Arrange separate, approved access to the key before resizing.
- The WD partition UUID is `F01A12D61A1299A4`. It currently has 999,845,634,048 bytes available. The gross sizes of raw p3 and p4 images together would leave 107,813,642,240 bytes before any other backup overhead. A full raw NVMe image exceeds the current free capacity.
- The Windows data backup is pending. Once authorized, preserve important Windows files to the WD disk, verify source and target checksums, and restore representative files to a separate location. Where rollback to the original Windows volume is required, use an institution-approved method to capture an offline restorable p3 image and preserve p4 recovery material. Verify the image against its source and confirm the institution can open the restored files, including applicable encrypted content.
- Exact GPT metadata and both EFI bootloader directories still need a separate verified export. An Ubuntu read-only administrator inspection can collect NTFS volume metadata and assist with these backups. Back up protected Ollama manifests separately and compare them with the existing registry digests as needed to complete the ASRLab backup inventory.

## Scoped implementation after approval

1. Drain work and record the ASRLab queue before reboot. Obtain institutional authorization for the measured resize, confirmed backups, recovery readiness and the maintenance reboot.
2. In Windows Disk Management, select the verified Windows OS NTFS volume and **Shrink Volume**. Confirm the consumed space, the supported shrink amount and the final target before applying. Leave the released region unallocated. The Windows partition retains its NTFS filesystem and identity.
3. Boot Windows again and verify the OS volume, expected size, BitLocker state, WinRE and access to selected files. Perform a full Windows shutdown before returning to Ubuntu. In Ubuntu, compare all partition boundaries and UUIDs against the preflight and verify that the gap is between p3 and p4.
4. With explicit approval for the observed gap, create one Linux data partition entirely inside it. Format only that new partition as ext4, label it `asrlab-data` and use its UUID at `/srv/asrlab-data`. Keep the WD disk and both UEFI entries intact. Verify boot into both operating systems and confirm the Ubuntu root free space remains at least 15 GiB.
5. If Windows needs its original size back while the gap is still free, Windows Disk Management can extend the volume back into the immediately adjacent space after approval. Once the new ext4 partition contains data, that extension requires a separate backup and migration plan. If the shrink is interrupted or either OS fails to boot, stop and use the verified backups and recovery media before further disk writes. [Microsoft volume extension guidance](https://learn.microsoft.com/en-us/windows-server/storage/disk-management/extend-a-basic-or-dynamic-volume)

Model migration and Qwen4 remain pending successful verification of the new dual-boot layout.
