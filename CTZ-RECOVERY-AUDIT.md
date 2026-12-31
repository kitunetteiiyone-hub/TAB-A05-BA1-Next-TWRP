# CTZ Recovery Audit — TAB-A05-BA1 / 01.01.000

> **Current status:** CI build succeeded. The first two static inspection passes have found no confirmed boot-stopping defect, but several configuration risks remain. No real-device boot, flash, root, or data-decryption test has been performed.

## Device facts established

- Device: Benesse Challenge Pad Next, TAB-A05-BA1 (CTZ)
- Android 9, build 01.01.000
- SoC: MediaTek MT8168A
- Recovery partition: `/dev/block/mmcblk0p15`, maximum 16 MiB
- Bootloader reports `unlocked: no` and `secure: yes`
- `/data`: ext4 FDE; successful TWRP decryption/mount is not yet established
- Work branch: `work/ctz-0101000-twrp-safety`
- Build commit: `59e72a99bc558bdb8ce392a2a3c9d61eefccadc5`

## CI build #3

- [GitHub Actions run #53021452362](https://github.com/kitunetteiiyone-hub/TAB-A05-BA1-Next-TWRP/actions/runs/53021452362)
- All 13 CI steps succeeded.
- Artifact: `CTZ-TWRP-recovery-59e72a99bc558bdb8ce392a2a3c9d61eefccadc5`
- `recovery.img`: 16,777,216 bytes (exactly 16 MiB; equal to the reported partition limit)
- SHA-256: `5e9dae8059edc8e995e3fde9eed384286e780707be4313444ee3d76500c168f7`
- Android boot image magic `ANDROID!` confirmed.

## Static audit — first two passes (2027-01-01)

### Confirmed
- [x] Boot image header is readable; page size is 2048 bytes.
- [x] Embedded kernel segment is 8,381,098 bytes and its SHA-256 is `44c33cf207f165fc88379ef09151a5c715e3e7e92e787801061a82f7abf567cf`, exactly matching the previously recorded stock kernel hash.
- [x] Ramdisk segment is LZMA-compressed and decompresses successfully; the resulting CPIO archive extracts successfully (507 manifest entries).
- [x] An appended FDT/DTB blob is present after the ramdisk. Its header is valid (FDT version 17, total size 101,453 bytes); strings include MediaTek MT8168 platform/device compatibles.
- [x] `etc/twrp.fstab` maps /data to the userdata by-name path and declares `encryptable=` pointing to the metadata by-name path. This is a configuration declaration, not proof that decryption works.
- [x] The recovery binary contains the `TW_EXCLUDE_MTP := true` marker and the user-facing `no_mtp=MTP support not included` string. No MTP-named executable or file was found in the extracted ramdisk.
- [x] Build log explicitly reports that the device tree uses a prebuilt kernel binary rather than building kernel source.
- [x] The core recovery and ADB executables are ARM64 ELF files; their expected ramdisk paths exist.
- [x] The main recovery service points to `/sbin/recovery`, which is present in the ramdisk.

### Findings requiring resolution
- **Missing optional init imports:** `init.rc` imports `/init.recovery.logd.rc` and `/init.recovery.nano.rc`, but neither file is present in the extracted ramdisk. This may only disable optional logging/editor services, but it needs confirmation against the Android 9 init behavior and build configuration.
- **Factory partition protection:** `etc/recovery.fstab` contains a `factory` ext4 entry with the `autoformat` option. Separately, `etc/twrp.fstab` exposes `/factory` with `display=factory` and does not explicitly set `wipeingui=0`. It is not yet proven which path is used by each recovery component, so this is a **potential data-loss hazard**, not a confirmed formatting event. Before any real-device test, confirm fstab precedence and disable automatic formatting / GUI wiping for factory if applicable.
- **MTP residue:** MTP-related triggers and configfs setup remain in `init.recovery.usb.rc` and `init.recovery.mt8168.rc`. The normal USB default is set to `adb`; the MTP branches are conditional. This is residue to clean up or validate, not by itself proof of a boot failure.
- **Partition capacity:** the image is exactly 16 MiB, equal to the reported partition limit. It has no spare partition capacity. Any future additions must be size-checked.
- **DTB/DTBO:** the DTB is present and identifies MT8168-related compatibles, but full board-specific DTBO/overlay matching and runtime hardware operation remain unverified.
- **Kernel:** the image uses the known stock prebuilt kernel, not a newly built kernel. This is useful for compatibility, but kernel changes are outside this build.

## Checklist

### Completed
- [x] Build Android 9 TWRP recovery image in CI
- [x] Validate image size against the 16 MiB partition limit
- [x] Verify recovery image SHA-256
- [x] Inspect boot image layout and extract ramdisk
- [x] Confirm embedded kernel hash matches the previously recorded stock kernel
- [x] Confirm appended MT8168-related FDT/DTB is structurally valid
- [x] Inspect TWRP fstab, MTP exclusion markers, core executable architecture and service paths

### Pending
- [ ] Resolve factory partition autoformat / wipe exposure before any device test
- [ ] Confirm missing init imports are harmless or correct the imports
- [ ] Audit remaining ramdisk init services, permissions, SELinux contexts and required binaries
- [ ] Decide whether to remove or retain dormant MTP init hooks, then rebuild only if justified
- [ ] Complete device-tree / DTBO compatibility cross-check
- [ ] Establish whether a documented, evidence-backed bootloader unlock or temporary-boot path exists
- [ ] Only if a genuinely non-writing boot path is available, consider a temporary boot test
- [ ] Verify display, touch, ADB and partition detection on-device
- [ ] Test /data decryption and mount capability
- [ ] Evaluate root and general-purpose Android options only after the above results

## Constraints

- No bootloader unlock method has been verified.
- Do not proceed with recovery partition writes while the bootloader is reported locked.
- Do not reuse old destructive Format/Wipe or F2FS-changing branches.
- Do not describe TWRP as working on-device, or claim root access, until demonstrated by actual tests.

## Static audit — source-code cross-check (2027-01-01)

### Factory wipe visibility: previous concern narrowed
- Compared the device's `recovery/root/etc/twrp.fstab` entry for `/factory` with TeamWin's Android 9 `partition.cpp` flag handling.
- In the referenced TWRP source, `Wipe_Available_in_GUI` initializes to false. It is enabled by the `wipeingui` / `formattable` flag when true; the `factory` entry has neither flag. Therefore, the earlier wording that the missing `wipeingui=0` itself exposed a GUI wipe action was too strong and is corrected: **GUI wipe exposure is not demonstrated by this entry**.
- The Android-style `recovery.fstab` still contains `wait,check,autoformat` for `/factory`. The exact interaction between this file, the TWRP-specific fstab, and recovery init/fs_mgr on this build has not yet been established. Keep it as an unresolved boot/mount-time formatting concern, not a confirmed formatting action.
- Source used for the flag-semantics cross-check: TeamWin Android 9 `bootable/recovery/partition.cpp` (public source).

### Additional USB observation
- The MT8168 init file sets the initial USB configuration to `adb`; MTP property handlers remain present but are conditional. The TWRP build's MTP exclusion marker is present. This supports the conclusion that the remaining MTP lines are dormant under the default configuration, but does not prove every possible USB property transition is disabled.

### Next investigation
- Trace which fstab is loaded by the exact TeamWin Android 9 recovery build and whether the Android `autoformat` token is interpreted by any active recovery component.
- Until that is resolved, do not test factory mounting or formatting on the device.

## Update log

- 2027-01-01: CI build #3 succeeded; image structure, stock kernel hash, ramdisk extraction and MT8168-related FDT were confirmed.
- 2027-01-01: Second static pass checked init service paths and ARM64 binaries; found two absent optional imports and a factory autoformat / wipe-exposure concern requiring resolution before device testing.
