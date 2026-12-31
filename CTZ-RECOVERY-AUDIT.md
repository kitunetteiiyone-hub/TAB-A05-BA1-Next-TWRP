# CTZ Recovery Audit — TAB-A05-BA1 / 01.01.000

> **Current status:** CI build succeeded. Static audit and all real-device tests remain incomplete. This page is a manually updated progress record; it does not update in the background.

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

**Important:** a successful build does not establish that the image boots, can be flashed, decrypts data, or provides root access.

## Checklist

### Completed
- [x] Build Android 9 TWRP recovery image in CI
- [x] Validate image size against the 16 MiB partition limit
- [x] Inspect basic boot-image header information
- [x] Verify recovery image SHA-256
- [x] Add MTP exclusion and rebuild successfully

### Pending
- [ ] Static audit of recovery ramdisk: fstab, init files, permissions, binaries
- [ ] Check consistency between MTP exclusion and remaining MTP references in init rc files
- [ ] Assess lack of spare capacity (image currently fills the partition exactly)
- [ ] Final compatibility cross-check of device tree, kernel and DTBO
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

- 2027-01-01: Recorded successful CI build #3; static image audit is the next stage.
