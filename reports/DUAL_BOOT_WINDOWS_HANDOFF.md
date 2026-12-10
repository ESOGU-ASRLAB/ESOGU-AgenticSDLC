# Dual-boot Windows maintenance handoff

## Pre-reboot checkpoint

Checked on 4 December 2026 at 12:33 Istanbul time. Both controller queues had zero ready, running or reconciliation-required jobs and zero started attempts. Ollama was idle. Ollama, SSH, RustDesk, rootless Docker, OpenClaw Gateway, native worker and dashboard were active and enabled. User lingering was enabled and the dashboard health check passed. UEFI still listed Ubuntu and Windows Boot Manager.

A fresh encrypted backup of both SQLite controllers passed integrity checks and byte-for-byte external readback. It is at `/media/matisse/New Volume/ASRLab-Archive/dual-boot-checkpoint-2026-12-04-123309/controller-checkpoint.tar.gz.gpg`, SHA-256 `0a59af1ce6ad32c7deff3f6917e01f430b39c702bc6ad8e5752a1c2ffa4095c5`. The earlier encrypted ASRLab archive passed another SHA-256 check. Keep both archives and confirm approved independent access to their private decryption key before resizing.

## Administrator backup and current readiness

On 4 December 2026 at 12:40 Istanbul time, both ASRLab controllers again reported no ready, running or reconciliation-required jobs and no started attempts. Ollama reported zero resident models and zero established client connections. All seven services were active and enabled. The dashboard health check passed. UEFI had no pending one-time override and still listed `0002 ubuntu` first and `0000 Windows Boot Manager` second.

The administrator backup succeeded in `/media/matisse/New Volume/ASRLab-Archive/dual-boot-admin-20261204-123743/`. Both WD checksum lists were independently rechecked. They cover the binary and text GPT exports, the EFI archive containing both bootloaders, NTFS metadata and all three pinned Ollama manifests. The GPT check reported no errors. The first console attempt stopped at the legacy-only manifest test, and the corrected run verified the active v2 tag paths. [Ollama 0.40.19 manifest implementation](https://github.com/ollama/ollama/blob/v0.40.19/manifest/manifest.go)

The p3 NTFS snapshot showed **64.40 GiB used and 765.64 GiB free** from 4,096-byte cluster counts. The p3 and p4 read-only probes and volume inspection exited zero. Those observations do not establish Windows' supported minimum partition size, BitLocker protection, Fast Startup settings or the result of a Windows filesystem check.

## First Windows boot for inspection

Finish or close other local work, leave the WD backup directory intact, and use a local or out-of-band console for the reboot. Select **Windows Boot Manager** using the one-time firmware menu or the existing Windows entry in GRUB. Use the existing menu selection only. Do not set a different permanent boot order. SSH and RustDesk access to the Ubuntu session will stop while Windows is running.

### Important Windows user files

1. In Windows, identify the WD Elements disk by its model, approximate 931 GiB capacity and the existing `ASRLab-Archive` folder. This read-only PowerShell command shows connected USB disk models, sizes and assigned letters.

   ```powershell
   Get-Disk | Where-Object BusType -eq USB | ForEach-Object {
       $_ | Select-Object Number, FriendlyName, Size
       Get-Partition -DiskNumber $_.Number | Get-Volume |
           Select-Object DriveLetter, FileSystemLabel, SizeRemaining
   }
   ```

2. On the verified WD drive, create a **new** `ASRLab-Archive\Windows-user-files-YYYYMMDD` directory. In File Explorer copy the institutional owner's important Desktop, Documents, Pictures, project folders and required app exports into separately named folders there. Include Downloads only where they contain important files. Use **Copy**, preserve the originals, and keep existing backup folders separate. Confirm cloud-only files needed for the backup are available locally under institutional policy. Save any institutional credentials or encryption recovery material through the approved recovery process.
3. Verify each selected set by comparing file names and counts and checking SHA-256 between source and destination. For example, after substituting the actual source and WD paths, this compares all regular files in one copied directory tree and prints only the verified count when they match. Use it on ordinary local folders. Review junctions, cloud placeholders and links individually before including them.

   ```powershell
   $source = 'C:\Users\ACCOUNT\Documents'
   $copy = 'E:\ASRLab-Archive\Windows-user-files-YYYYMMDD\Documents'

   function Get-TreeChecksums([string]$path) {
       $base = (Get-Item -LiteralPath $path -ErrorAction Stop).FullName.TrimEnd('\') + '\'
       Get-ChildItem -LiteralPath $base -Recurse -File -Force -ErrorAction Stop |
           ForEach-Object {
               [PSCustomObject]@{
                   Path = $_.FullName.Substring($base.Length)
                   Hash = (Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256 -ErrorAction Stop).Hash
               }
           }
   }

   $original = @(Get-TreeChecksums $source)
   $backup = @(Get-TreeChecksums $copy)
   if ($original.Count -eq 0 -or $backup.Count -ne $original.Count -or
       (Compare-Object $original $backup -Property Path,Hash)) {
       throw 'Backup verification failed. Review the file list before proceeding.'
   }
   "Verified files: $($backup.Count)"
   ```

4. Open representative files directly from the WD copy to check usability. Record the folders and counts protected. If any important set is missing or inaccessible, keep the resize on hold.

### Read-only checks in Windows Terminal (Admin)

Run this PowerShell block on Windows. It derives the OS drive letter and prints the partition identity, current NTFS usage, supported minimum partition size, BitLocker status, hibernation availability, Fast Startup registry setting, dirty flag, filesystem status and Windows Recovery status.

```powershell
$drive = $env:SystemDrive.TrimEnd(':')
$p = Get-Partition -DriveLetter $drive
$p | Select-Object DiskNumber, PartitionNumber, Offset, Size, GptType
Get-Disk -Number $p.DiskNumber | Select-Object Number, FriendlyName, UniqueId, Size, PartitionStyle
$v = Get-Volume -DriveLetter $drive
$v | Select-Object DriveLetter, FileSystem, HealthStatus, Size, SizeRemaining,
    @{Name='UsedBytes'; Expression={$_.Size - $_.SizeRemaining}}
$limit = Get-PartitionSupportedSize -DriveLetter $drive
$limit | Select-Object SizeMin, SizeMax
'Supported shrink (MiB): {0}' -f [math]::Floor(($p.Size - $limit.SizeMin) / 1MB)
manage-bde -status $env:SystemDrive
powercfg /a
reg.exe query 'HKLM\SYSTEM\CurrentControlSet\Control\Session Manager\Power' /v HiberbootEnabled
fsutil dirty query $env:SystemDrive
chkdsk $env:SystemDrive
reagentc /info
```

- **BitLocker**. Record conversion, protection and lock status. If encryption is enabled, verify that the institution's authorized administrator can actually retrieve the matching 48-digit recovery key from independent approved storage or institutional IT. Record availability only. Keep the key out of scripts, archives and chat. Leave the protection configuration in place during preflight. [Find your BitLocker recovery key](https://support.microsoft.com/en-us/windows/security/encryption/find-your-bitlocker-recovery-key)
- **Fast Startup**. In **Control Panel → Hardware and Sound → Power Options → Choose what the power buttons do**, note whether **Turn on fast startup** is checked, unchecked or unavailable. Compare this with `powercfg /a` and `HiberbootEnabled`. A missing registry value alone is inconclusive. [Microsoft Fast Startup documentation](https://learn.microsoft.com/en-us/troubleshoot/windows-client/setup-upgrade-and-drivers/fast-startup-causes-system-hibernation-shutdown-fail)
- **NTFS and WinRE**. The status-only `chkdsk` command has no repair switch. Record the dirty-bit result, any reported errors and the WinRE location. Pause for separate review if the volume is dirty, the results conflict, or Windows asks to schedule a repair. [Microsoft CHKDSK documentation](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/chkdsk)

### Obtain the live Disk Management limit

1. Press **Win+R**, enter `diskmgmt.msc`, and open Disk Management under the authorized administrator account. Identify the OS volume on the Crucial CT1000P3PSSD8 by the roughly 830.04 GiB size and the previously confirmed 122,683,392-byte offset. Exclude EFI, Microsoft Reserved, Recovery, Ubuntu and the WD disk from selection.
2. Right-click that OS volume and choose **Shrink Volume**. Record **Total size before shrink in MB** and **Size of available shrink space in MB**. Click **Cancel**.
3. The proposed target requires **645,163 MiB** of supported shrink and `SizeMin` at or below **214,748,364,800 bytes**. If Windows shows a different current size, use its measured geometry to recompute before approving any change. At the expected coordinates, the resulting display would be **204800 MB** for Windows, releasing about **630.04 GiB**. [Microsoft Disk Management guidance](https://learn.microsoft.com/windows-server/storage/disk-management/shrink-a-basic-volume) · [Get-PartitionSupportedSize](https://learn.microsoft.com/en-us/powershell/module/storage/get-partitionsupportedsize?view=windowsserver2025-ps)

### Return to Ubuntu after inspection

Save reports on the WD drive without recovery keys. Close Windows work and use `shutdown /s /t 0` for a full shutdown. Power on again and choose **ubuntu** in the one-time menu, or allow the current Ubuntu-first order to take effect. Send the Windows measurements and a summary of the verified file backup, without personal filenames or secrets. Recheck the GPT layout and ASRLab services after returning. This inspection run ends with all partitions at their original sizes.

## Exact Disk Management resize after the approval gate

1. Reopen **Disk Management → right-click the verified Windows NTFS OS volume → Shrink Volume**.
2. Confirm the reported total and available shrink values are unchanged. Enter **645163** in **Enter the amount of space to shrink in MB** only if the displayed **Total size after shrink in MB** is **204800** and the verified available amount is sufficient.
3. Click **Shrink** once. Expect approximately **630.04 GiB Unallocated** immediately after the Windows partition and before the existing recovery partition. Leave it unallocated. EFI, Microsoft Reserved, Windows Recovery and Ubuntu remain in their current positions. [Microsoft Disk Management guidance](https://learn.microsoft.com/windows-server/storage/disk-management/shrink-a-basic-volume)
4. Verify Windows starts normally at the new size. Recheck selected user files, BitLocker status, the filesystem and WinRE. After completing Windows verification, save work and perform a full shutdown with `shutdown /s /t 0`. Select Ubuntu when starting again. [Microsoft full shutdown guidance](https://learn.microsoft.com/en-us/troubleshoot/windows-client/setup-upgrade-and-drivers/fast-startup-causes-system-hibernation-shutdown-fail)
5. In Ubuntu, compare the current GPT, p1 through p5 sector boundaries, NTFS and ext4 identities and UEFI entries against the recorded baseline. Only after verifying the actual gap and obtaining separate authorization may a new Linux partition and ext4 filesystem be created in that gap.

This checkpoint ends before reboot. No firmware selection, partition, mount, encryption or service configuration was changed by the Ubuntu inspection.
