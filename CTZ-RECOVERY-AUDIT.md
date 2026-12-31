# CTZ Recovery Audit — TAB-A05-BA1 / 01.01.000

> **Current status:** CI build succeeded and first static image inspection is complete. The image is structurally readable and contains the expected stock kernel plus an MT8168 device tree. No real-device boot, flash, root, or data-decryption test has been performed.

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

## Static audit — first pass (2027-01-01)

### Confirmed
- [x] Boot image header is readable; page size is 2048 bytes.
- [x] Embedded kernel segment is 8,381,098 bytes and its SHA-256 is `44c33cf207f165fc88379ef09151a5c715e3e7e92e787801061a82f7abf567cf`, exactly matching the previously recorded stock kernel hash.
- [x] Ramdisk segment is LZMA-compressed and decompresses successfully; the resulting CPIO archive extracts successfully (507 manifest entries).
- [x] An appended FDT/DTB blob is present after the ramdisk. Its header is valid (FDT version 17, total size 101,453 bytes); strings include MediaTek MT8168 platform/device compatibles.
- [x] `etc/twrp.fstab` maps /data to the userdata by-name path and declares `encryptable=` pointing to the metadata by-name path. This is a configuration declaration, not proof that decryption works.
- [x] The recovery binary contains the `TW_EXCLUDE_MTP := true` marker and the user-facing `no_mtp=MTP support not included` string. No MTP-named executable or file was found in the extracted ramdisk.
- [x] Build log explicitly reports that the device tree uses a prebuilt kernel binary rather than building kernel source.

### Findings / open questions
- MTP-related triggers and configfs setup remain in `init.recovery.usb.rc` and `init.recovery.mt8168.rc`. The normal USB default is set to `adb`; the MTP branches appear conditional/dormant unless `sys.usb.config` is changed to an MTP mode. This is residue to clean up or validate, not by itself proof of a boot failure.
- The image is exactly 16 MiB, so it has no spare partition capacity even though the meaningful image payload ends before the final padding. Any future additions must be size-checked.
- The DTB is present and identifies MT8168-related compatibles, but full board-specific DTBO/overlay matching and runtime hardware operation remain unverified.
- The kernel is the known stock prebuilt binary, not a newly built kernel. This is useful for compatibility, but means kernel changes are outside this build.

## Checklist

### Completed
- [x] Build Android 9 TWRP recovery image in CI
- [x] Validate image size against the 16 MiB partition limit
- [x] Verify recovery image SHA-256
- [x] Inspect boot image layout and extract ramdisk
- [x] Confirm embedded kernel hash matches the previously recorded stock kernel
- [x] Confirm appended MT8168-related FDT/DTB is structurally valid
- [x] Inspect TWRP fstab and MTP exclusion markers

### Pending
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

## Update log

- 2027-01-01: CI build #3 succeeded; first static audit confirmed boot image layout, stock kernel hash, ramdisk extraction, MT8168-related FDT and fstab declarations. Remaining MTP init hooks and full DTBO/runtime checks are open.
