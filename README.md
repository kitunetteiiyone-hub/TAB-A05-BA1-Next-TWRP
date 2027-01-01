# TAB-A05-BA1 (CTZ) recovery research

Device target: Benesse Challenge Pad Next / Panasonic TAB-A05-BA1, Android 9 build 01.01.000, MediaTek MT8168A.

This repository contains a source-built TWRP recovery image and a static compatibility audit. A successful CI build is **not** proof that the image boots or operates on the tablet.

## Current status

- Latest confirmed successful recovery build: **CI run #48**, config commit `635c7ce433678c7917b26191b835c7604564a9ad`.
- Run #48 completed source sync, source/device-tree validation, recovery build, image validation, ramdisk/crypto audit, and artifact upload successfully.
- The generated `recovery.img` is **16,777,216 bytes (exactly 16 MiB, with no spare partition margin)**.
- Extracted image SHA-256: `3b52cedd92d5d88145b47a17c866b20e4826bfd4af59ac9bffba6f8d5477bcc1`.
- Artifact: `CTZ-TWRP-recovery-635c7ce433678c7917b26191b835c7604564a9ad` (artifact ID `18396868019`); archive size 16,677,284 bytes; retained until **2027-01-15 11:00:23 UTC**.
- Artifact ZIP SHA-256: `0825c0ffafeb84fec62878f136b6d4bc4715deb7564619d0d6be3372106557f0`. This is the ZIP digest, **not** the extracted `recovery.img` digest.
- The static image audit passed: 507 ramdisk entries, 85 recursive ELF objects, MTK HAL/HIDL/VINTF/init/ADB/TrustZone checks, /factory protection, and all 44/44 DTBO external fixups resolved against 186 base-FDT symbols.
- Run #48 took about 19 minutes 50 seconds end-to-end; the recovery build command itself took about 13 minutes 10 seconds. These are one-run observations, not guaranteed future durations.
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
