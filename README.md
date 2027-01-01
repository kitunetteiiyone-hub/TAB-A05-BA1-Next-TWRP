# TAB-A05-BA1 (CTZ) recovery research

Device target: Benesse Challenge Pad Next / Panasonic TAB-A05-BA1, Android 9 build 01.01.000, MediaTek MT8168A.

This repository contains a source-built TWRP recovery image and a static compatibility audit. A successful CI build is **not** proof that the image boots or operates on the tablet.

## Current status

- Latest confirmed successful recovery build: **CI run #51**, config commit `a65a85027f742961b58e036e1ce7d4c67ab9099f`.
- Run #51 completed source sync, source/device-tree validation, recovery build, image validation, ramdisk/crypto audit, and artifact upload successfully.
- The generated `recovery.img` is **16,777,216 bytes (exactly 16 MiB, with no spare partition margin)**.
- Extracted image SHA-256: `b0fa12bf129c86a38ac878c2216027505a53d42175aaf85ea0a5b4b196429a56`.
- Artifact: `CTZ-TWRP-recovery-a65a85027f742961b58e036e1ce7d4c67ab9099f` (artifact ID `18400750293`); archive size 16,675,933 bytes; retained until **2027-01-15 12:07:57 UTC**.
- Artifact ZIP SHA-256: `82db8678891813d0555660c63069447f8f3bb330217f47b1eae7251b4fa2ff13`. This is the ZIP digest, **not** the extracted `recovery.img` digest.
- The static image audit passed: 507 ramdisk entries, 85 recursive ELF objects, MTK HAL/HIDL/VINTF/init/ADB/TrustZone checks, /factory protection, and all 44/44 DTBO external fixups resolved against 186 base-FDT symbols. The embedded recovery DTBO includes both AUO and KD panel compatible nodes; the referenced kernel defconfig selects the AUO LCM driver, but the physical panel and runtime binding remain unverified.
- Run #51 completed successfully; the detailed artifact layout and ramdisk inventory are recorded in DEVICE-OBSERVATIONS-2027-01-01.md.
- No on-device boot, recovery flash, bootloader unlock, root, display/touch/USB validation, TEE runtime test, or /data decryption test has been completed.
- The tablet's bootloader was observed as locked and secure. No safe, verified non-writing boot route is established.
- The image must not be treated as ready to flash.

Real-device observations gathered on 2027-01-01 (1920×1200/60 Hz display, NVT touchscreen and separate NVT pen input) are recorded in [DEVICE-OBSERVATIONS-2027-01-01.md](DEVICE-OBSERVATIONS-2027-01-01.md).

See the [detailed CTZ recovery audit](https://github.com/kitunetteiiyone-hub/TAB-A05-BA1-Next-TWRP/blob/work/ctz-0101000-twrp-safety/CTZ-RECOVERY-AUDIT.md).

## Build

The maintained workflow is `.github/workflows/build.yml`. It builds the Android 9 TWRP recovery source, checks the image size, runs the ramdisk/dependency audit, and uploads a short-lived workflow artifact. It does not flash a device.

The default branch's scheduled relay dispatches the maintained workflow on `work/ctz-0101000-twrp-safety`. Obsolete legacy workflows have been removed from the branch tips.

## Safety notes

- Do not apply old patches or any automatic format/wipe modifications. The unused legacy patch files have been removed from the branch tips.
- Do not write to recovery, boot, vbmeta, or user-data partitions as part of this repository's static audit.
- The current recovery fstabs omit `/factory` `autoformat`, and the TWRP fstab keeps `/factory` display-only. The audit does not authorize formatting or writing to that partition.
- Private signing material must not be committed. See `SECURITY.md` for the public-history key exposure note.
- Do not claim TWRP, root, or data decryption works until independently and safely demonstrated.

## Source references

- Original device-tree source: https://github.com/Maitani-Sakura/android_device_sts-tottori_a05ba
- Kernel source: https://github.com/coara-chocomaru/mt8168_a05ba_kernel
- TWRP Android 9 manifest: https://github.com/minimal-manifest-twrp/platform_manifest_twrp_omni/tree/twrp-9.0
