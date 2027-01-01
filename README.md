# TAB-A05-BA1 (CTZ) recovery research

Device target: Benesse Challenge Pad Next / Panasonic TAB-A05-BA1, Android 9 build 01.01.000, MediaTek MT8168A.

This repository contains a source-built TWRP recovery image and a static compatibility audit. A successful CI build is **not** proof that the image boots or operates on the tablet.

## Current status

- Latest confirmed successful recovery build: CI run #46, commit `2e874d401d5cd1136a8b0007445ff51cf09f8b47`.
- Run #46 completed all build, image-validation, ramdisk/crypto-audit, and artifact-upload steps successfully.
- Artifact: `CTZ-TWRP-recovery-2e874d401d5cd1136a8b0007445ff51cf09f8b47` (artifact ID `18395617789`); archive size 16,678,715 bytes; retained until 2027-01-15 10:19:44 UTC.
- Artifact ZIP SHA-256: `6c4660d17c27bec44a4e49ed44f8da84a3268538a55244428f24ad3993e8ecd0`. This is the ZIP digest, **not** the extracted `recovery.img` digest.
- The workflow validates that `recovery.img` is non-empty and no larger than the 16 MiB recovery partition. The exact image size/hash for run #46 has not yet been independently recorded here.
- Earlier run #45 produced a 16,777,216-byte image (exactly 16 MiB, with no margin); do not assume run #46 has the same image size or hash.
- No on-device boot, recovery flash, bootloader unlock, root, display/touch/USB validation, TEE test, or /data decryption test has been completed.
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
